import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] - [%(levelname)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("tournament_app.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout) 
    ]
)

matches = [
    {
        "match_id": "M01",
        "team_a": "T1",
        "team_b": "GenG",
        "score_a": 2,
        "score_b": 1,
        "status": "Completed"
    },
    {
        "match_id": "M02",
        "team_a": "JDG",
        "team_b": "BLG",
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
]

def determine_winner(match: dict) -> str:
    """Xác định kết quả hoặc đội chiến thắng của một trận đấu.

    Args:
        match (dict): Dictionary thông tin trận đấu.

    Returns:
        str: Tên đội thắng, "Draw" nếu hòa, hoặc "Not Started" nếu chưa đá.
    """
    try:
        if match["status"] == "Pending":
            return "Not Started"
        
        score_a = match["score_a"]
        score_b = match["score_b"]
        
        if score_a > score_b:
            return match["team_a"]
        elif score_b > score_a:
            return match["team_b"]
        else:
            return "Draw"
            
    except KeyError as e:
        logging.error(f"Dữ liệu trận đấu thiếu key bắt buộc: {e}")
        return "Data Error"


def get_valid_score(team_name: str) -> int:
    """Yêu cầu người dùng nhập điểm số hợp lệ (số nguyên >= 0).

    Args:
        team_name (str): Tên đội bóng cần nhập điểm.

    Returns:
        int: Điểm số hợp lệ.
    """
    while True:
        try:
            score_input = input(f"Nhập điểm {team_name}: ").strip()
            score = int(score_input)
            if score < 0:
                logging.error(f"Negative score input detected: {score}")
                print("Điểm số phải lớn hơn hoặc bằng 0.")
                continue
            return score
        except ValueError:
            logging.error(f"Invalid score input. Error: invalid literal for int() with base 10: '{score_input}'")
            print("Điểm số phải là số nguyên. Vui lòng nhập lại.")


def display_matches(match_list: list) -> None:
    """Hiển thị danh sách lịch thi đấu và kết quả."""
    print("\n--- LỊCH THI ĐẤU & KẾT QUẢ ---")
    if not match_list:
        print("Hiện chưa có trận đấu nào trong hệ thống.")
        logging.info("User viewed the match list.")
        return

    print(f"{'Mã trận':<10} | {'Đội A':<15} | {'Đội B':<15} | {'Tỷ số':<7} | Trạng thái")
    print("-" * 70)
    
    for match in match_list:
        try:
            score_str = f"{match['score_a']}-{match['score_b']}"
            print(f"{match['match_id']:<10} | {match['team_a']:<15} | {match['team_b']:<15} | {score_str:<7} | {match['status']}")
        except KeyError as e:
            logging.error(f"Lỗi hiển thị trận đấu do thiếu key: {e}")
            
    logging.info("User viewed the match list.")


def add_match(match_list: list) -> None:
    """Thêm một trận đấu mới vào hệ thống với các bẫy dữ liệu chặt chẽ."""
    print("\n--- THÊM TRẬN ĐẤU MỚI ---")
    match_id = input("Nhập mã trận đấu: ").strip()
    
    if not match_id:
        print("Mã trận đấu không được để trống.")
        logging.warning("User tried to add a match with empty match ID.")
        return

   
    if any(m.get("match_id") == match_id for m in match_list):
        print(f"Lỗi: Mã trận đấu {match_id} đã tồn tại.")
        logging.warning(f"Match ID {match_id} already exists.")
        return

    team_a = input("Nhập tên Đội A: ").strip()
    team_b = input("Nhập tên Đội B: ").strip()

    if not team_a or not team_b:
        print("Tên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    new_match = {
        "match_id": match_id,
        "team_a": team_a,
        "team_b": team_b,
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
    match_list.append(new_match)
    print(f"\nThành công: Đã thêm trận đấu {match_id}.")
    logging.info(f"Match {match_id} added successfully")


def update_score(match_list: list) -> None:
    """Cập nhật tỷ số trận đấu, xử lý bẫy logic ẩn tỷ số 0-0."""
    print("\n--- CẬP NHẬT TỶ SỐ TRẬN ĐẤU ---")
    match_id = input("Nhập mã trận đấu cần cập nhật: ").strip()
    
   
    match = next((m for m in match_list if m.get("match_id") == match_id), None)
    
    if not match:
        print(f"Không tìm thấy trận đấu mang mã {match_id}.")
        logging.warning(f"User tried to update non-existing match {match_id}")
        return

    print(f"\nTrận đấu: {match['team_a']} vs {match['team_b']} ({match['status']})")
    
    score_a = get_valid_score(match['team_a'])
    score_b = get_valid_score(match['team_b'])
    
    status = "Completed"
    if score_a == 0 and score_b == 0:
        confirm = input("Tỷ số đang là 0-0. Trọng tài có xác nhận trận đã hoàn thành không? (y/n): ").strip().lower()
        if confirm != 'y':
            status = "Pending"

   
    match["score_a"] = score_a
    match["score_b"] = score_b
    match["status"] = status

    print(f"\nThành công: Đã cập nhật tỷ số trận đấu {match_id}.")
    logging.info(f"Match {match_id} score updated successfully")


def generate_report(match_list: list) -> None:
    """Tạo báo cáo thống kê các trận đấu đã hoàn thành."""
    print("\n--- BÁO CÁO THỐNG KÊ GIẢI ĐẤU ---")
    completed_matches = [m for m in match_list if m.get("status") == "Completed"]

    if not completed_matches:
        print("Chưa có trận đấu nào hoàn thành.")
        print("Tổng số trận đã hoàn thành: 0")
        logging.info("User generated tournament report.")
        return

    for match in completed_matches:
        winner = determine_winner(match)
        print(f"{match['match_id']}: {match['team_a']} {match['score_a']}-{match['score_b']} {match['team_b']} | Kết quả: {winner}")

    print(f"\nTổng số trận đã hoàn thành: {len(completed_matches)}")
    logging.info("User generated tournament report.")


def main():
    while True:
        print("\n===== HỆ THỐNG QUẢN LÝ GIẢI ĐẤU RIKKEI ESPORTS =====")
        print("1. Hiển thị lịch thi đấu & Kết quả")
        print("2. Thêm trận đấu mới")
        print("3. Cập nhật tỷ số trận đấu")
        print("4. Báo cáo thống kê")
        print("5. Thoát chương trình")
        print("==================================================")
        
        choice = input("Chọn chức năng (1-5): ").strip()
        
        if choice == "1":
            display_matches(matches)
        elif choice == "2":
            add_match(matches)
        elif choice == "3":
            update_score(matches)
        elif choice == "4":
            generate_report(matches)
        elif choice == "5":
            logging.info("Hệ thống đóng và thoát chương trình.")
            print("Cảm ơn bạn đã sử dụng hệ thống!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập lại từ 1 đến 5.")
            logging.warning("Invalid menu choice selected")


if __name__ == "__main__":
    main() 