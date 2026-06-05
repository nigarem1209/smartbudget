from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status, viewsets
from django.conf import settings
from django.db.models import Sum
from django.utils import timezone
from .models import AIInsight, ChatHistory
from apps.transactions.models import Transaction
import json


class AIChatView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        message = request.data.get('message', '').strip()
        if not message:
            return Response({'error': 'Message is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Save user message
        ChatHistory.objects.create(user=user, role='user', message=message)

        # Build context from real data
        now = timezone.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        txns = Transaction.objects.filter(user=user, transaction_date__gte=month_start)
        monthly_income = txns.filter(transaction_type='income').aggregate(t=Sum('amount'))['t'] or 0
        monthly_expenses = txns.filter(transaction_type='expense').aggregate(t=Sum('amount'))['t'] or 0
        top_categories = list(
            txns.filter(transaction_type='expense')
            .values('category__name')
            .annotate(total=Sum('amount'))
            .order_by('-total')[:5]
        )

        # Convert decimals to floats for JSON serialization
        for cat in top_categories:
            cat['total'] = float(cat['total'])

        context = f"""Foydalanuvchi ma'lumotlari:
- Bu oylik daromad: {float(monthly_income):,.0f} so'm
- Bu oylik xarajat: {float(monthly_expenses):,.0f} so'm
- Qolgan mablag': {float(monthly_income - monthly_expenses):,.0f} so'm
- Eng ko'p xarajat kategoriyalari: {json.dumps(top_categories, ensure_ascii=False)}"""

        ai_response = self._get_ai_response(message, context, user)

        # Save AI response
        ChatHistory.objects.create(user=user, role='assistant', message=ai_response)

        return Response({
            'message': ai_response,
            'context': {
                'monthly_income': float(monthly_income),
                'monthly_expenses': float(monthly_expenses),
            }
        })

    def _get_ai_response(self, message, context, user):
        errors = []
        # Try Gemini first
        gemini_key = settings.GEMINI_API_KEY
        if gemini_key:
            try:
                from google import genai
                client = genai.Client(api_key=gemini_key)
                prompt = f"""Siz Smart Budget AI platformasining professional moliyaviy yordamchisiz. 
Foydalanuvchiga uning quyidagi haqiqiy moliyaviy ma'lumotlari asosida tahliliy va foydali maslahatlar bering:

{context}

Foydalanuvchi savoli: {message}

Javob berishda quyidagilarga amal qiling:
1. O'zbek tilida, do'stona va professional tonda javob bering.
2. Ma'lumotlarni tahlil qilib, tejash yoki daromadni oshirish bo'yicha aniq takliflar bering.
3. Raqamlarni chiroyli formatda ko'rsating (masalan: 1 500 000 so'm).
4. Agar xarajatlar yuqori bo'lsa, qaysi kategoriyalarni kamaytirish kerakligini ayting.
5. Javobingiz qisqa, lekin mazmunli bo'lsin."""
                response = client.models.generate_content(
                    model='gemini-3-flash-preview',
                    contents=prompt
                )
                return response.text
            except Exception as e:
                with open('ai_error.log', 'a', encoding='utf-8') as f:
                    import traceback
                    f.write(f"\n--- {timezone.now()} ---\n")
                    f.write(f"Gemini Error: {str(e)}\n")
                    f.write(traceback.format_exc())
                errors.append(f"Gemini error: {str(e)}")
                print(f"Gemini Error: {str(e)}")


        # Try OpenAI
        openai_key = settings.OPENAI_API_KEY
        if openai_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=openai_key)
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": f"Siz moliyaviy yordamchisiz. {context}"},
                        {"role": "user", "content": message}
                    ],
                    max_tokens=500
                )
                return response.choices[0].message.content
            except Exception as e:
                errors.append(f"OpenAI error: {str(e)}")
                print(f"OpenAI Error: {str(e)}")

        # Fallback smart response
        fallback = self._smart_fallback(message, context)
        if errors:
            return f"{fallback}\n\n(Eslatma: AI servislari ulanishda xatolik yuz berdi: {'; '.join(errors)})"
        return fallback

    def _smart_fallback(self, message, context):
        msg = message.lower()
        if any(w in msg for w in ['xarajat', 'sarfla', 'ishlatd']):
            return f"Bu oy xarajatlaringiz haqida ma'lumot: {context.split('Bu oylik xarajat:')[1].split('n')[0].strip()} so'm sarfladingiz. Tejash uchun kichik xarajatlarni kamaytiring."
        if any(w in msg for w in ['daromad', 'maosh', 'kirim']):
            return f"Bu oygi daromadingiz: {context.split('Bu oylik daromad:')[1].split('s')[0].strip()} so'm."
        if any(w in msg for w in ['maslahat', 'tavsi', 'qil']):
            return "Tavsiyalarim: 1) Kafe va restoran xarajatlarini 20% kamaytiring. 2) Transport uchun ommaviy transportdan foydalaning. 3) Har oyda kamida 10% tejab qo'ying."
        return "Savolingiz uchun rahmat! Moliyaviy ma'lumotlaringizni tahlil qilyapman. Aniqroq savol bersangiz, to'liqroq javob bera olaman."


class ChatHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        history = ChatHistory.objects.filter(user=request.user).order_by('created_at')[:50]
        return Response([{
            'id': str(h.id),
            'role': h.role,
            'message': h.message,
            'created_at': h.created_at.isoformat(),
        } for h in history])

    def delete(self, request):
        ChatHistory.objects.filter(user=request.user).delete()
        return Response({'message': 'Chat history cleared.'})


class AIInsightView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        insights = AIInsight.objects.filter(user=request.user, is_read=False)[:10]
        return Response([{
            'id': str(i.id),
            'type': i.insight_type,
            'title': i.title,
            'message': i.message,
            'created_at': i.created_at.isoformat(),
        } for i in insights])


class TextParseView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        text = request.data.get('text', '')
        if not text:
            return Response({'error': 'Text required.'}, status=status.HTTP_400_BAD_REQUEST)

        import re
        amount_match = re.search(r'(\d[\d\s]*)\s*so\'?m', text, re.IGNORECASE)
        amount = int(amount_match.group(1).replace(' ', '')) if amount_match else 0
        is_income = any(w in text.lower() for w in ['oldim', 'keldim', 'kirim', 'maosh', 'ish haqi'])
        t_type = 'income' if is_income else 'expense'

        category_map = {
            'taksi': 'Transport', 'mashina': 'Transport', 'avtobus': 'Transport',
            'non': 'Oziq-ovqat', 'go\'sht': 'Oziq-ovqat', 'ovqat': 'Oziq-ovqat',
            'dori': 'Salomatlik', 'shifo': 'Salomatlik',
            'kino': 'Ko\'ngil ochar', 'o\'yin': 'Ko\'ngil ochar',
        }
        category = 'Boshqa'
        for kw, cat in category_map.items():
            if kw in text.lower():
                category = cat
                break

        return Response({
            'text': text,
            'amount': amount,
            'type': t_type,
            'category': category,
            'description': text,
        })
