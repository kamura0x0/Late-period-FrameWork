from django import forms

from .models import Equipment


class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        # 状態は 貸出/返却 ボタンで変えるので、フォームには出さない
        fields = ["name", "location", "category"]
