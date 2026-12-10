# lendapp3（後期 第3回：ForeignKey でテーブルをつなぐ）

第2回の備品貸出アプリに、カテゴリ（Category）と貸出履歴（Loan）を追加したもの。

## 起動
VS Code で Reopen in Container して、/app で次を実行する。

    python manage.py makemigrations equipment
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver 0.0.0.0:8000

## 課題（STEP 1〜4）
- STEP 1：Category を作り、Equipment.category（ForeignKey）でつないだ
- STEP 2：Loan（貸出履歴）と Equipment.current_loan を作った
- STEP 3：貸出で Loan を作成、返却で returned_at を記録（履歴は残す）。Equipment から borrower と due_date を削除
- STEP 4：「自分の貸出」画面（/my/）

## 成績用課題① 完成したもの
### 難易度1（2つとも完成）
- カテゴリで絞り込む：一覧の選択欄で絞り込める。URL は /?category=1 の形
  - views.py の equipment_list で request.GET.get("category") を受け取り filter(category_id=...)
- 期限切れを赤・太字で強調する：返却予定日が今日より前で、まだ返却していない貸出を赤・太字＋「（期限切れ）」表示
  - View から today を渡し、テンプレートで loan.due_date < today と比べる
  - 一覧（/）と自分の貸出（/my/）の両方に対応

  ### 難易度2（2つとも完成）
- 「自分の貸出」から返却できる：/my/ の未返却の行に返却ボタン（POST）
  - views.py の loan_return で get_object_or_404(Loan, pk=pk, borrower=request.user) とし、自分の Loan だけ返却できる
- 備品ごとの貸出履歴ページ（/<pk>/history/）：一覧の「履歴」リンクから開く
  - views.py の equipment_history で item.loans を取得し、history.html に表示

### 難易度3（②のみ完成）
- 貸出期間を選べる（3日・7日・14日）：一覧の貸出ボタンの横の選択欄で選ぶ
  - list.html の貸出フォームに <select name="days"> を追加
  - views.py の equipment_lend で request.POST.get("days") を受け取り、3・7・14 以外は 7 にする
