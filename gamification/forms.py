import uuid

from django import forms
from django.conf import settings

from accounts.photo_field import PhotoField
from accounts.services import square_photo
from .models import CoinCategory, Reward
from .services import MAX_AWARD, MAX_COIN


class RequestForm(forms.Form):
    key = forms.UUIDField(widget=forms.HiddenInput, initial=uuid.uuid4)


class AwardForm(RequestForm):
    student_id = forms.ChoiceField(label='O‘quvchi')
    category_id = forms.ModelChoiceField(label='Sabab kategoriyasi (ixtiyoriy)',
        queryset=CoinCategory.objects.filter(is_active=True), required=False)
    amount = forms.IntegerField(label='Coin miqdori', min_value=1, max_value=MAX_AWARD,
                                help_text=f'Bir martada 1–{MAX_AWARD} coin.')


class JournalCoinForm(AwardForm):
    """Owner request 2026-12-19: one box in the journal; 5 gives coins, -3 takes them away."""
    amount = forms.IntegerField(label='Coin (+ yoki −)', min_value=-MAX_AWARD, max_value=MAX_AWARD)

    def clean_amount(self):
        amount = self.cleaned_data['amount']
        if amount == 0:
            raise forms.ValidationError('0 dan farqli son kiriting: 5 qo‘shadi, -3 ayiradi.')
        return amount


JOURNAL_DEDUCTION_REASON = 'Jurnal orqali ayirildi'


class ReasonForm(RequestForm):
    reason = forms.CharField(label='Sabab', max_length=300)


class DeductForm(ReasonForm):
    amount = forms.IntegerField(label='Ayiriladigan coin', min_value=1, max_value=MAX_COIN,
                                widget=forms.NumberInput(attrs={'inputmode': 'numeric'}))
    field_order = ['amount', 'reason']


class AdjustForm(ReasonForm):
    amount = forms.IntegerField(label='Tuzatish (+ yoki −)', min_value=-MAX_COIN, max_value=MAX_COIN)


class RedeemForm(ReasonForm):
    student_id = forms.ModelChoiceField(label='O‘quvchi', queryset=None)
    reward_id = forms.ModelChoiceField(label='Sovg‘a', queryset=Reward.objects.filter(is_active=True))
    quantity = forms.IntegerField(label='Soni', min_value=1, max_value=MAX_COIN, initial=1)


class CategoryForm(RequestForm, forms.ModelForm):
    reason = forms.CharField(label='O‘zgarish sababi', max_length=300)
    expected_version = forms.IntegerField(widget=forms.HiddenInput, required=False)

    class Meta:
        model = CoinCategory
        fields = ['name', 'suggested_amount', 'is_active']


READY_PHOTOS = {name: name.capitalize() for name in
    ('daftar', 'ruchka', 'kitob', 'ryukzak', 'koptok', 'termos', 'quloqchin', 'shokolad')}


class RewardForm(RequestForm, forms.ModelForm):
    ready_photo = forms.ChoiceField(label='Tayyor rasm', required=False,
        choices=[('', 'Tanlanmagan'), *READY_PHOTOS.items()], help_text='O‘z rasmingiz bo‘lsa, uni pastda yuklang.')
    photo = PhotoField(label='O‘z rasmingiz', required=False, help_text='O‘quvchilar do‘konida ko‘rinadi. JPG, PNG yoki WebP, 4 MB gacha.')
    reason = forms.CharField(label='O‘zgarish/qoldiq sababi', max_length=300)
    expected_version = forms.IntegerField(widget=forms.HiddenInput, required=False)

    class Meta:
        model = Reward
        fields = ['name', 'coin_price', 'stock', 'is_active']

    def clean_photo(self):
        upload = self.cleaned_data['photo']
        if not upload:
            return None
        if upload.size > 4 * 1024 * 1024:
            raise forms.ValidationError('Rasm 4 MB dan kichik bo‘lsin.')
        upload.seek(0)
        return square_photo(upload, size=480)

    def clean(self):
        data = super().clean()
        ready = data.pop('ready_photo', '')
        if ready and not data.get('photo'):
            data['photo'] = (settings.BASE_DIR / 'static' / 'gifts' / f'{ready}.jpg').read_bytes()
        return data
