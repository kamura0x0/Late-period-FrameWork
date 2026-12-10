from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import EquipmentForm
from .models import Category, Equipment, Loan


def equipment_list(request):
    """一覧（誰でも見られる）。?category=1 でカテゴリを絞り込む"""
    items = Equipment.objects.select_related("category")

    # 成績用課題（難易度1）：カテゴリで絞り込む
    category_id = request.GET.get("category", "")
    if category_id.isdigit():
        items = items.filter(category_id=category_id)

    return render(request, "equipment/list.html", {
        "items": items,
        "categories": Category.objects.all(),
        "selected_category": category_id,
        # 成績用課題（難易度1）：期限切れの判定に使う今日の日付
        "today": timezone.localdate(),
    })


@login_required
def equipment_create(request):
    """登録：GET は空フォーム、POST は検証して保存"""
    if request.method == "POST":
        form = EquipmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("equipment:list")
    else:
        form = EquipmentForm()
    return render(request, "equipment/form.html", {"form": form})


@login_required
def equipment_update(request, pk):
    """編集：GET は既存値入りフォーム、POST は更新"""
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        form = EquipmentForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect("equipment:list")
    else:
        form = EquipmentForm(instance=item)
    return render(request, "equipment/form.html", {"form": form})


@login_required
def equipment_delete(request, pk):
    """削除：GET は確認画面、POST で削除"""
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        item.delete()
        return redirect("equipment:list")
    return render(request, "equipment/confirm_delete.html", {"item": item})


@login_required
def equipment_lend(request, pk):
    """貸出（画面なし）：Loan を1件作り、状態を貸出中にする"""
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST" and item.status == "available":
        # 成績用課題（難易度3）：貸出期間を選べる（3日・7日・14日）
        days = request.POST.get("days", "7")
        days = int(days) if days in ("3", "7", "14") else 7
        Loan.objects.create(
            equipment=item,
            borrower=request.user,
            due_date=timezone.localdate() + timedelta(days=days),
        )
        item.status = "lent"
        item.save()
    return redirect("equipment:list")


@login_required
def equipment_return(request, pk):
    """返却（画面なし）：今の Loan に返却日時を入れる（履歴は消さない）"""
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        loan = item.current_loan
        if loan:
            loan.returned_at = timezone.now()
            loan.save()
        item.status = "available"
        item.save()
    return redirect("equipment:list")


@login_required
def my_loans(request):
    """自分の貸出：ログイン中のユーザーの分だけ"""
    loans = Loan.objects.filter(borrower=request.user).select_related("equipment")
    return render(request, "equipment/my_loans.html", {
        "loans": loans,
        "today": timezone.localdate(),
    })

@login_required
def loan_return(request, pk):
    """自分の貸出から返却：自分の Loan だけ返却できる"""
    # borrower=request.user も条件に入れるので、他人の Loan の番号なら 404 になる
    loan = get_object_or_404(Loan, pk=pk, borrower=request.user)
    if request.method == "POST" and loan.returned_at is None:
        loan.returned_at = timezone.now()
        loan.save()
        item = loan.equipment
        item.status = "available"
        item.save()
    return redirect("equipment:my_loans")

def equipment_history(request, pk):
    """備品ごとの貸出履歴"""
    item = get_object_or_404(Equipment, pk=pk)
    loans = item.loans.select_related("borrower")
    return render(request, "equipment/history.html", {
        "item": item,
        "loans": loans,
    })