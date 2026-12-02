# Báo cáo So sánh Classifier — Module D Email & Bảo mật

> **Ngày tạo:** 2026-11-20 17:52
> **Dataset:** `data\emails_labeled.jsonl` (44 mẫu)  
> **Phương pháp đánh giá:** Stratified 5-Fold Cross Validation

---

## 1. Baseline — TF-IDF (word + char\_wb) + Logistic Regression

**Mô hình:** `sklearn.linear_model.LogisticRegression` (C=1.0, class_weight=balanced, max_iter=200) trên `FeatureUnion` gồm word và char\_wb TF-IDF.

### Kết quả Cross Validation (5 fold)

| Chỉ số | Giá trị |
|---|---|
| **Macro-F1 trung bình** | **0.8602** |
| Độ lệch chuẩn Macro-F1 | ±0.1350 |
| F1 từng fold | 1.0000, 0.6429, 1.0000, 0.7917, 0.8667 |
| Thời gian inference TB | 1.786 ms/mẫu |

### Classification Report (tích lũy 5 fold)

```
              precision    recall  f1-score   support

announcement       0.71      0.91      0.80        11
  coursework       0.92      1.00      0.96        11
       other       0.88      0.64      0.74        11
    phishing       1.00      0.91      0.95        11

    accuracy                           0.86        44
   macro avg       0.88      0.86      0.86        44
weighted avg       0.88      0.86      0.86        44

```

---

## 2. Phân tích & Quyết định

### Quyết định phương pháp chính

**Chọn: Baseline TF-IDF+LR** làm phương pháp phân loại chính vì:

1. **Chạy offline hoàn toàn** — đảm bảo Constitution V (demo không phụ thuộc mạng).
2. **Thời gian baseline đo được:** 1.786 ms/mẫu trên lần chạy này.
3. **Miễn phí** — không tốn API quota.
4. **Macro-F1 ≥ 0.86** trên dataset tổng hợp.

### Hạn chế & Hướng cải thiện

- Dataset hiện tại (44 mẫu) còn nhỏ — cần ≥ 300 mẫu để F1 có ý nghĩa thống kê (plan § A11).
- TF-IDF yếu với email viết tắt / không dấu — xem xét thêm bước chuẩn hoá.

---

*Tạo tự động bởi `modules/email_security/classifier/compare.py` — Module D (Hoàng Minh)*
