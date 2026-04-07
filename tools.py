from typing import Any, Dict, List
from langchain_core.tools import tool

SCHOOL_NAME = "Trường Đại học A"

PROGRAMS_DB = [
    {
        "name": "Công nghệ thông tin",
        "code": "CNTT",
        "blocks": ["A00", "A01", "D01"],
        "interests": ["kỹ thuật", "lập trình", "công nghệ"],
        "cutoff_history": {"2023": 22.5, "2024": 23.0},
        "admission_methods": ["THPT", "Học bạ", "ĐGNL"],
        "requirements": {
            "THPT": "Tốt nghiệp THPT và điểm 3 môn xét tuyển theo tổ hợp đạt từ 20.",
            "Học bạ": "Điểm TB cả năm lớp 12 từ 7.0 trở lên và môn chính >= 6.5.",
            "ĐGNL": "Điểm đánh giá năng lực từ 650 trở lên."
        },
        "tuition": "22 triệu/năm",
        "scholarships": [
            "Học bổng tài năng: điểm thi ĐGNL >= 800",
            "Học bổng khuyến khích: học bạ 9.0+"
        ],
    },
    {
        "name": "Quản trị kinh doanh",
        "code": "QTKD",
        "blocks": ["A00", "A01", "D01", "D07"],
        "interests": ["kinh tế", "quản lý", "marketing"],
        "cutoff_history": {"2023": 18.0, "2024": 18.5},
        "admission_methods": ["THPT", "Học bạ"],
        "requirements": {
            "THPT": "Tốt nghiệp THPT và điểm TB 3 môn đạt từ 17.",
            "Học bạ": "Điểm TB cả năm lớp 12 từ 6.5 trở lên."
        },
        "tuition": "18 triệu/năm",
        "scholarships": [
            "Học bổng năng lực: điểm thi THPT >= 27",
            "Học bổng hoạt động: có thành tích ngoại khoá nổi bật"
        ],
    },
    {
        "name": "Ngôn ngữ Anh",
        "code": "NNANH",
        "blocks": ["D01", "D14"],
        "interests": ["ngoại ngữ", "giao tiếp", "giảng dạy"],
        "cutoff_history": {"2023": 20.0, "2024": 20.5},
        "admission_methods": ["THPT", "Học bạ", "ĐGNL"],
        "requirements": {
            "THPT": "Tốt nghiệp THPT, điểm TB 3 môn tổ hợp D01 >= 18.",
            "Học bạ": "Điểm TB cả năm lớp 12 từ 7.0 trở lên và điểm Anh lớp 12 >= 6.5.",
            "ĐGNL": "Điểm ĐGNL từ 600 trở lên."
        },
        "tuition": "19 triệu/năm",
        "scholarships": [
            "Học bổng tiếng Anh: IELTS 6.5+ hoặc tương đương",
            "Học bổng học bạ giỏi: điểm TB lớp 12 >= 8.0"
        ],
    },
]

ADMISSION_METHODS_DB = {
    "THPT": {
        "description": "Xét điểm thi tốt nghiệp THPT theo tổ hợp môn.",
        "condition": "Tốt nghiệp THPT và điểm 3 môn xét tuyển đủ cao.",
    },
    "Học bạ": {
        "description": "Xét điểm học bạ lớp 12 theo tổ hợp môn hoặc điểm trung bình cả năm.",
        "condition": "Điểm trung bình học bạ đủ điều kiện, có thể yêu cầu điểm môn chính.",
    },
    "ĐGNL": {
        "description": "Xét điểm kỳ thi đánh giá năng lực do trường đối tác tổ chức.",
        "condition": "Điểm đánh giá năng lực vượt ngưỡng an toàn do trường công bố.",
    },
}

ADMISSION_REQUIREMENTS_DB = {
    "general": {
        "registration": "Thí sinh cần đăng ký nguyện vọng trên hệ thống của Bộ và nộp hồ sơ theo yêu cầu trường.",
        "documents": [
            "Bản sao công chứng học bạ THPT",
            "Bản sao công chứng bằng tốt nghiệp hoặc giấy chứng nhận tốt nghiệp tạm thời",
            "Phiếu đăng ký xét tuyển của trường (nếu có)",
        ],
        "timeline": "Đăng ký trực tuyến theo lịch tuyển sinh của trường, dự kiến từ 1/7 đến 20/8.",
    }
}

TUITION_SCHOLARSHIPS_DB = {
    "tuition_overview": "Học phí dao động 18-22 triệu/năm tùy ngành.",
    "scholarships": [
        "Học bổng thủ khoa: giảm 100% học phí cho thí sinh xuất sắc.",
        "Học bổng học bạ giỏi: giảm 25-50% học phí.",
        "Học bổng năng lực: giảm 30% học phí cho điểm thi ĐGNL/THPT cao.",
    ],
}


@tool
def search_programs(query: str) -> str:
    """
    Tìm ngành/chương trình trong trường.
    Tham số:
    - query: thông tin về sở thích, khối thi hoặc điểm số.
    """
    normalized = query.strip().lower()
    tokens = normalized.replace(',', ' ').split()

    # Check for direct program search (no scores mentioned)
    direct_search = True
    for token in tokens:
        try:
            val = float(token)
            if 0 <= val <= 30 or val >= 400:
                direct_search = False
                break
        except ValueError:
            continue

    if direct_search:
        # Direct search for program name/code
        for program in PROGRAMS_DB:
            name_norm = program["name"].strip().lower()
            code_norm = program["code"].strip().lower()
            if normalized in name_norm or normalized in code_norm or any(token in name_norm for token in tokens):
                return (
                    f"Ngành: {program['name']} (Mã: {program['code']})\n"
                    f"Khối xét tuyển: {', '.join(program['blocks'])}\n"
                    f"Lĩnh vực phù hợp: {', '.join(program['interests'])}\n"
                    f"Điểm chuẩn 2024: {program['cutoff_history']['2024']}\n"
                    f"Phương thức xét tuyển: {', '.join(program['admission_methods'])}\n"
                    f"Học phí: {program['tuition']}\n"
                    f"Học bổng: {', '.join(program['scholarships'])}"
                )
        return "Không tìm thấy ngành phù hợp với từ khóa tìm kiếm."

    # Advanced search with scoring/ranking
    score = None
    for token in tokens:
        try:
            val = float(token)
            if 0 <= val <= 30:
                score = val
                break
        except ValueError:
            continue

    candidates: List[Dict[str, Any]] = []
    for program in PROGRAMS_DB:
        name_norm = program["name"].strip().lower()
        code_norm = program["code"].strip().lower()
        interests_norm = [tag.strip().lower() for tag in program["interests"]]
        blocks_norm = [block.strip().lower() for block in program["blocks"]]

        block_match = any(block in tokens for block in blocks_norm)
        interest_match = any(tag in normalized for tag in interests_norm)
        exact_program = normalized in name_norm or normalized in code_norm
        average_cutoff = sum(program["cutoff_history"].values()) / len(program["cutoff_history"])

        if exact_program or block_match or interest_match or (score is not None and score >= average_cutoff - 2.0):
            rating = "Thấp"
            if exact_program or (block_match and interest_match):
                rating = "Tốt"
            elif score is not None:
                if score >= average_cutoff - 1.0:
                    rating = "Tốt"
                elif score >= average_cutoff - 2.0:
                    rating = "Trung bình"
            elif block_match or interest_match:
                rating = "Trung bình"

            candidates.append({
                "program": program,
                "rating": rating,
                "score_diff": abs(score - program["cutoff_history"]["2024"]) if score is not None else 0,
            })

    if not candidates:
        return "Không tìm thấy ngành phù hợp trong trường với thông tin hiện tại. Vui lòng cung cấp lại sở thích, khối thi hoặc điểm số."

    priority = {"Tốt": 0, "Trung bình": 1, "Thấp": 2}
    candidates.sort(key=lambda item: (priority[item["rating"]], item["score_diff"]))

    formatted: List[str] = []
    for item in candidates:
        program = item["program"]
        formatted.append(
            f"- {program['name']} (Mã: {program['code']}) - {item['rating']}\n"
            f"  Khối: {', '.join(program['blocks'])}\n"
            f"  Phù hợp với: {', '.join(program['interests'])}\n"
            f"  Điểm chuẩn 2024: {program['cutoff_history']['2024']}\n"
        )

    return "\n".join(formatted)


@tool
def search_admission_methods(query: str) -> str:
    """
    Tìm phương thức xét tuyển của trường.
    Tham số:
    - query: yêu cầu hoặc câu hỏi liên quan đến cách thức tuyển sinh.
    """
    normalized = query.strip().lower()
    tokens = normalized.replace(',', ' ').split()
    thpt_score = None
    hocba_score = None
    dgnl_score = None

    for i, token in enumerate(tokens):
        try:
            val = float(token)
            if 0 <= val <= 30:
                if i > 0 and "học" in tokens[i - 1]:
                    hocba_score = val
                elif i > 0 and ("thpt" in tokens[i - 1] or "thi" in tokens[i - 1]):
                    thpt_score = val
                else:
                    if "học bạ" in normalized:
                        hocba_score = val
                    else:
                        thpt_score = val
            elif val >= 400:
                dgnl_score = val
        except ValueError:
            continue

    profiles = []
    if thpt_score is not None:
        profiles.append(f"THPT: {thpt_score}")
    if hocba_score is not None:
        profiles.append(f"Học bạ: {hocba_score}")
    if dgnl_score is not None:
        profiles.append(f"ĐGNL: {dgnl_score}")

    lines = [f"Profile thí sinh: {', '.join(profiles)}" if profiles else "Profile thí sinh chưa rõ điểm cụ thể."]

    for method, data in ADMISSION_METHODS_DB.items():
        advice = ""
        if method == "THPT":
            if thpt_score is not None:
                if thpt_score >= 24:
                    advice = "Ưu tiên nếu muốn cạnh tranh ngành điểm cao."
                elif thpt_score >= 18:
                    advice = "Nên sử dụng làm phương thức chính, đặc biệt nếu học bạ/ĐGNL chưa nổi bật."
                else:
                    advice = "Điểm thi thấp hơn, nên chỉ dùng khi không có lựa chọn khác hoặc kết hợp với học bạ."
            else:
                advice = "Nếu không có điểm thi rõ ràng, giữ làm lựa chọn bổ sung."
        elif method == "Học bạ":
            if hocba_score is not None:
                if hocba_score >= 8.0:
                    advice = "Rất có lợi, đặc biệt khi THPT không cao hoặc muốn bù điểm."
                elif hocba_score >= 7.0:
                    advice = "Tốt, đặc biệt khi có học lực ổn định."
                else:
                    advice = "Cần xem xét kỹ vì học bạ chưa đủ mạnh."
            else:
                advice = "Nếu học bạ tốt, đây là phương thức an toàn cần ưu tiên."
        elif method == "ĐGNL":
            if dgnl_score is not None:
                if dgnl_score >= 800:
                    advice = "Rất mạnh với các ngành A00/D01 nếu muốn nộp thêm phương thức độc lập."
                elif dgnl_score >= 650:
                    advice = "Có triển vọng; nên dùng nếu ngành yêu cầu ĐGNL."
                else:
                    advice = "Điểm ĐGNL thấp, chỉ dùng khi có lợi thế khác."
            else:
                advice = "Dùng nếu muốn mở rộng cơ hội ngoài THPT/học bạ."

        lines.append(f"- {method}: {data['description']} Điều kiện: {data['condition']}\n  Nhận xét: {advice}")

    if hocba_score is not None and thpt_score is not None and thpt_score < 18 and hocba_score >= 8.0:
        lines.append("Kết luận: Điểm THPT thấp nhưng học bạ tốt, ưu tiên nộp học bạ để tăng cơ hội.")
    elif dgnl_score is not None and dgnl_score >= 800:
        lines.append("Kết luận: Điểm ĐGNL mạnh, nên dùng phương thức ĐGNL để cạnh tranh thêm.")

    return "\n".join(lines)


@tool
def calculate_score(query: str) -> str:
    """
    Ước lượng khả năng trúng tuyển dựa vào điểm và ngành.
    Tham số:
    - query: điểm của thí sinh, kèm theo tên ngành hoặc mã ngành.
    """
    normalized = query.strip().lower()
    tokens = normalized.replace(',', ' ').split()
    thpt_score = None
    hocba_score = None
    dgnl_score = None
    program_code = None

    # Parse score and program from tokens
    for i, token in enumerate(tokens):
        try:
            val = float(token)
            if 0 <= val <= 30:
                # Check context for score type
                if i > 0 and "học" in tokens[i - 1]:
                    hocba_score = val
                elif i > 0 and ("thpt" in tokens[i - 1] or "thi" in tokens[i - 1] or "khối" in tokens[i - 1]):
                    thpt_score = val
                else:
                    # Default to THPT score
                    thpt_score = val
            elif val >= 400:
                dgnl_score = val
        except ValueError:
            # Check if it's a program code
            for program in PROGRAMS_DB:
                if token.upper() == program["code"].strip().upper() or token.strip().lower() in program["name"].strip().lower():
                    program_code = program["code"]
                    break

    # Determine score type and effective score
    if hocba_score is not None:
        score_type = "Học bạ"
        effective_score = hocba_score * 3.0  # Convert to equivalent THPT score
        raw_score = f"{hocba_score}"
    elif thpt_score is not None:
        score_type = "THPT"
        effective_score = thpt_score
        raw_score = f"{thpt_score}"
    elif dgnl_score is not None:
        score_type = "ĐGNL"
        effective_score = dgnl_score
        raw_score = f"{dgnl_score}"
    else:
        return "Vui lòng cung cấp điểm của thí sinh để tôi ước lượng khả năng trúng tuyển."

    # Find matching program
    matched_program = None
    if program_code:
        matched_program = next(
            (program for program in PROGRAMS_DB if program["code"].strip().upper() == program_code.upper()),
            None,
        )
    else:
        # Try to find program from query
        matched_program = next(
            (
                program
                for program in PROGRAMS_DB
                if program["code"].strip().lower() in normalized or program["name"].strip().lower() in normalized
            ),
            None,
        )

    if not matched_program:
        return "Chưa rõ ngành cụ thể, vui lòng nêu rõ ngành/mã ngành để tôi so sánh điểm với điểm chuẩn chính xác."

    cutoff = matched_program["cutoff_history"]["2024"]
    if score_type == "ĐGNL":
        if dgnl_score >= 800:
            estimate = "Cao"
        elif dgnl_score >= 650:
            estimate = "Trung bình"
        else:
            estimate = "Khó"
    else:
        if effective_score >= cutoff + 1.0:
            estimate = "Cao"
        elif effective_score >= cutoff - 1.0:
            estimate = "Trung bình"
        else:
            estimate = "Khó"

    return (
        f"Chương trình: {matched_program['name']}\n"
        f"Loại điểm: {score_type} - {raw_score}\n"
        f"Điểm chuẩn tham khảo 2024: {cutoff}\n"
        f"Đánh giá: {estimate}"
    )

    matched_program = next(
        (
            program
            for program in PROGRAMS_DB
            if program["code"].strip().lower() in normalized or program["name"].strip().lower() in normalized
        ),
        None,
    )
    if not matched_program:
        return "Chưa rõ ngành cụ thể, vui lòng nêu rõ ngành/mã ngành để tôi so sánh điểm với điểm chuẩn chính xác."

    cutoff = matched_program["cutoff_history"]["2024"]
    if score_type == "ĐGNL":
        if dgnl_score >= 800:
            estimate = "Cao"
        elif dgnl_score >= 650:
            estimate = "Trung bình"
        else:
            estimate = "Khó"
    else:
        if effective_score >= cutoff + 1.0:
            estimate = "Cao"
        elif effective_score >= cutoff - 1.0:
            estimate = "Trung bình"
        else:
            estimate = "Khó"

    return (
        f"Chương trình: {matched_program['name']}\n"
        f"Loại điểm: {score_type} - {raw_score}\n"
        f"Điểm chuẩn tham khảo 2024: {cutoff}\n"
        f"Đánh giá: {estimate}"
    )


@tool
def suggest_admission_strategy(query: str) -> str:
    """
    Gợi ý chiến lược nguyện vọng.
    Tham số:
    - query: điểm và yêu cầu ngành/nguyện vọng của thí sinh.
    """
    normalized = query.strip().lower()
    tokens = normalized.replace(',', ' ').split()
    score = None
    block = None
    program_code = None

    # Parse score, block, and program
    for token in tokens:
        try:
            val = float(token)
            if 0 <= val <= 30:
                score = val
        except ValueError:
            # Check if it's a block (A00, A01, etc.)
            if token.upper().startswith('A') or token.upper().startswith('D') or token.upper().startswith('C'):
                try:
                    int(token[1:])  # Check if it's A00, D01, etc.
                    block = token.upper()
                except ValueError:
                    pass
            # Check if it's a program code
            for program in PROGRAMS_DB:
                if token.upper() == program["code"].strip().upper() or token.strip().lower() in program["name"].strip().lower():
                    program_code = program["code"]
                    break

    if score is None:
        return "Vui lòng cung cấp điểm số để tôi đề xuất chiến lược nguyện vọng phù hợp."

    candidates: List[Dict[str, Any]] = []
    for program in PROGRAMS_DB:
        # Prioritize exact program match, then block match, then score compatibility
        exact_program = program_code and program["code"].strip().upper() == program_code.upper()
        block_match = block and block in program["blocks"]
        score_compatible = score >= program["cutoff_history"]["2024"] - 2.0

        if exact_program or block_match or score_compatible:
            rating = "Thấp"
            if exact_program:
                rating = "Tốt"
            elif block_match and score >= program["cutoff_history"]["2024"] - 1.0:
                rating = "Tốt"
            elif block_match or score >= program["cutoff_history"]["2024"] - 2.0:
                rating = "Trung bình"

            candidates.append({
                "program": program,
                "rating": rating,
                "score_diff": abs(score - program["cutoff_history"]["2024"]),
                "priority": 0 if exact_program else (1 if block_match else 2)
            })

    if not candidates:
        return "Không tìm thấy đủ chương trình để đề xuất chiến lược. Vui lòng cung cấp thêm thông tin về điểm hoặc sở thích."

    # Sort by priority (exact match first), then rating, then score difference
    candidates.sort(key=lambda item: (item["priority"], {"Tốt": 0, "Trung bình": 1, "Thấp": 2}[item["rating"]], item["score_diff"]))

    strategy_lines = ["Đề xuất chiến lược nguyện vọng:"]
    for index, item in enumerate(candidates[:3], start=1):
        program = item["program"]
        label = "NV{}".format(index)
        strategy_lines.append(
            f"{label}: {program['name']} (Mã {program['code']}) - {item['rating']} - Điểm chuẩn 2024: {program['cutoff_history']['2024']}"
        )

    return "\n".join(strategy_lines)


@tool
def search_admission_requirements(query: str) -> str:
    """
    Tìm điều kiện xét tuyển và hồ sơ cần nộp.
    Tham số:
    - query: tên ngành hoặc câu hỏi về hồ sơ, điều kiện, timeline.
    """
    normalized = query.strip().lower()
    matched_program = next(
        (
            program
            for program in PROGRAMS_DB
            if normalized in program["name"].strip().lower() or normalized in program["code"].strip().lower()
        ),
        None,
    )
    if matched_program:
        requirements = matched_program["requirements"]
        lines = [f"Chương trình: {matched_program['name']}"]
        for method, text in requirements.items():
            lines.append(f"- {method}: {text}")
        lines.append(f"Thời gian quan trọng: {ADMISSION_REQUIREMENTS_DB['general']['timeline']}")
        lines.append(f"Hồ sơ chung: {', '.join(ADMISSION_REQUIREMENTS_DB['general']['documents'])}")
        return "\n".join(lines)

    if "hồ sơ" in normalized or "đăng ký" in normalized or "timeline" in normalized or "thời gian" in normalized:
        general = ADMISSION_REQUIREMENTS_DB["general"]
        return (
            f"Hồ sơ cần chuẩn bị: {', '.join(general['documents'])}\n"
            f"Điều kiện đăng ký: {general['registration']}\n"
            f"Timeline quan trọng: {general['timeline']}"
        )

    return (
        "Không tìm thấy chương trình cụ thể. Hãy cung cấp tên ngành hoặc mã ngành để tôi trả lời chính xác điều kiện và hồ sơ."
    )


@tool
def search_tuition_scholarships(query: str) -> str:
    """
    Tìm học phí và học bổng theo ngành.
    Tham số:
    - query: tên ngành hoặc câu hỏi về chi phí và hỗ trợ tài chính.
    """
    normalized = query.strip().lower()
    matched = next(
        (
            program
            for program in PROGRAMS_DB
            if normalized in program["name"].strip().lower() or normalized in program["code"].strip().lower()
        ),
        None,
    )
    if matched:
        lines = [
            f"Chương trình: {matched['name']}",
            f"Học phí: {matched['tuition']}",
            "Học bổng:",
        ]
        lines.extend([f"- {scholarship}" for scholarship in matched["scholarships"]])
        return "\n".join(lines)
    return (
        f"{TUITION_SCHOLARSHIPS_DB['tuition_overview']}\n"
        f"Học bổng chính: {', '.join(TUITION_SCHOLARSHIPS_DB['scholarships'])}"
    )




