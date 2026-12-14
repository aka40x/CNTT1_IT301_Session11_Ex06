"""Chương trình menu dòng lệnh màn hình bếp Jollibee. Chạy: python main.py"""
from man_hinh_bep import make_board, add_order, finish, bench_window, SCREEN_SIZE

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== JOLLIBEE - MÀN HÌNH BẾP =====")
    print("1. Xem màn hình")
    print("2. Thêm đơn")
    print("3. Bếp làm xong đơn")
    print("4. Đo ba cách giữ N đơn gần nhất")
    print("5. Thoát")


def view_board(board):
    """Chức năng 1: in từng đơn trên màn hình (cũ nhất trước) và số đơn đang hiện."""
    for code, dish in board.orders:
        print(f"{code} | {dish}")
    print(f"Đang hiện {len(board.orders)}/{SCREEN_SIZE} đơn")


def add_new_order(board):
    """Chức năng 2: hỏi tên món, thêm đơn; nếu có đơn bị đẩy ra thì báo."""
    text = input("Món: ")
    (code, dish), pushed_out = add_order(board, text)
    print(f"Đã thêm {code}: {dish}.")
    if pushed_out is not None:
        print(f"{pushed_out[0]} rời màn hình.")


def finish_order(board):
    """Chức năng 3: hỏi mã đơn, bếp làm xong thì bỏ khỏi màn hình."""
    text = input("Mã đơn: ")
    code, dish = finish(board, text)
    print(f"Đã xong {code}: {dish}.")


def run_benchmark():
    """Chức năng 4: in bảng thời gian ba cách giữ N phần tử gần nhất."""
    print("n | del items[0] (ms) | cắt lát (ms) | deque (ms)")
    for n, del_ms, slice_ms, deque_ms in bench_window(SIZES):
        print(f"{n} | {del_ms:.1f} | {slice_ms:.1f} | {deque_ms:.1f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    board = make_board()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                view_board(board)
            elif choice == "2":
                add_new_order(board)
            elif choice == "3":
                finish_order(board)
            elif choice == "4":
                run_benchmark()
            elif choice == "5":
                print("Bếp đóng ca. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            # hết dữ liệu nhập hoặc Ctrl+C: thoát êm
            print()
            print("Bếp đóng ca. Tạm biệt!")
            break
        except Exception as error:
            # lỗi bất ngờ cũng không làm chương trình dừng
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()
