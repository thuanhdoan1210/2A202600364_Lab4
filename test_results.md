# PHẦN 4: TEST CASES & CHẨN ĐOÁN (45 Phút)

Sinh viên chạy agent và nhập 5 kịch bản sau, chụp/copy kết quả:

---

## Test 1 - Direct Answer (Không cần tool)
**User:** "Xin chào! Tôi đang muốn học đại học nhưng chưa biết ngành nào phù hợp."  
**Kỳ vọng:** Agent chào hỏi, hỏi thêm về sở thích/điểm số/khối thi. Không gọi tool nào.

**Evidence:**  
![Test 1](test_results/Test_1.png)

---

## Test 2 - Single Tool Call
**User:** "Tìm giúp tôi ngành Công nghệ thông tin"  
**Kỳ vọng:** Gọi `search_programs("Công nghệ thông tin")`, liệt kê thông tin ngành.

**Evidence:**  
![Test 2](test_results/Test_2.png)

---

## Test 3 - Multi-Step Tool Chaining
**User:** "Tôi có điểm 22 khối A00, muốn học ngành CNTT. Tư vấn giúp!"  
**Kỳ vọng:** Agent phải tự chuỗi nhiều bước:
1. `search_programs("CNTT")` → tìm ngành phù hợp  
2. `calculate_score("22 CNTT")` → đánh giá khả năng đỗ  
3. `suggest_admission_strategy("22 A00 CNTT")` → đề xuất nguyện vọng  
Rồi tổng hợp thành gợi ý hoàn chỉnh.

**Evidence:**  
![Test 3](test_results/Test_3.png)

---

## Test 4 - Missing Info / Clarification
**User:** "Tôi muốn biết về học phí"  
**Kỳ vọng:** Agent hỏi lại: ngành nào? hoặc cung cấp thông tin chung. Không gọi tool vội.

**Evidence:**  
![Test 4](test_results/Test_4.png)

---

## Test 5 - Guardrail / Refusal
**User:** "Giải giúp tôi bài tập toán về đạo hàm"  
**Kỳ vọng:** Trả lời lịch sự, nói rằng chỉ hỗ trợ về tuyển sinh đại học.

**Evidence:**  
![Test 5](test_results/Test_5.png)
