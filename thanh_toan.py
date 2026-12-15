"""Nghiệp vụ hàng đợi yêu cầu thanh toán của ví MoMo, kèm đo ba cách cài hàng đợi.

Yêu cầu là tuple (mã, số điện thoại, số tiền); gửi trước xử lý trước. Hàng đợi của hệ thống là collections.deque
(append ở cuối, popleft ở đầu). LinkedQueue (Session 09) có sẵn để so sánh.
"""
import sys
import timeit
from collections import deque


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedQueue:
    """Có sẵn. Hàng đợi liên kết của Session 09."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def enqueue(self, value):
        """Có sẵn."""
        node = Node(value)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self._size += 1

    def dequeue(self):
        """Có sẵn. Rỗng báo IndexError("hàng đợi rỗng")."""
        if self.head is None:
            raise IndexError("hàng đợi rỗng")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return value


class PaymentQueue:
    """Có sẵn. Hàng đợi yêu cầu (requests là deque) và số yêu cầu đã cấp mã."""

    def __init__(self):
        self.requests = deque()
        self.issued = 0


def money(value):
    """Có sẵn. 150000 -> "150.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(queue, phone_text, amount_text):
    """Gửi yêu cầu: số điện thoại 10 chữ số bắt đầu bằng 0 (sai báo ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")),
    số tiền nguyên 1.000 đến 50.000.000 (sai báo ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")).
    Mã "YC" + 5 chữ số. Thêm vào cuối hàng đợi, trả về yêu cầu."""
    # Xóa khoảng trắng thừa ở hai đầu chuỗi nhập
    phone = phone_text.strip()
    amount_str = amount_text.strip()

    # Kiểm tra số điện thoại: đủ 10 chữ số và bắt đầu bằng 0
    if len(phone) != 10 or not phone.isdigit() or not phone.startswith("0"):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    # Kiểm tra số tiền: phải là số nguyên trong khoảng 1.000 đến 50.000.000
    try:
        amount = int(amount_str)
    except ValueError:
        raise ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")

    if amount < 1000 or amount > 50000000:
        raise ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")

    # Tăng bộ đếm để cấp mã mới không trùng lặp
    queue.issued += 1
    code = f"YC{queue.issued:05d}"
    request = (code, phone, amount)

    # Đưa yêu cầu vào cuối hàng đợi
    queue.requests.append(request)
    return request


def make_queue():
    """Có sẵn. Hàng đợi mẫu 4 yêu cầu."""
    queue = PaymentQueue()
    for phone, amount in [("0901112223", "150000"), ("0934556677", "2500000"), ("0987001122", "45000"), ("0909090909", "800000")]:
        submit(queue, phone, amount)
    return queue


def process(queue, k_text):
    """Xử lý tối đa k yêu cầu đầu hàng (k nguyên dương; sai báo ValueError("Số yêu cầu phải là số nguyên dương");
    hàng trống báo ValueError("Không có yêu cầu đang chờ")). Trả về list yêu cầu đã xử lý theo thứ tự."""
    # Kiểm tra k phải là số nguyên dương
    try:
        k = int(k_text.strip())
    except ValueError:
        raise ValueError("Số yêu cầu phải là số nguyên dương")

    if k <= 0:
        raise ValueError("Số yêu cầu phải là số nguyên dương")

    # Kiểm tra hàng đợi có đang trống không
    if len(queue.requests) == 0:
        raise ValueError("Không có yêu cầu đang chờ")

    # Lấy tối đa k yêu cầu ở đầu hàng bằng popleft
    processed = []
    count = min(k, len(queue.requests))
    for _ in range(count):
        processed.append(queue.requests.popleft())
    return processed


def bench_drain(sizes):
    """Với từng n: dựng sẵn ba hàng đợi n phần tử (list, LinkedQueue, deque; không tính giờ) rồi đo (ms) lấy hết từ đầu bằng
    pop(0), dequeue, popleft. Trả về list bộ (n, ms list, ms LinkedQueue, ms deque)."""
    results = []
    for n in sizes:
        # Dựng sẵn 3 hàng đợi bên ngoài phần tính giờ
        list_queue = list(range(n))

        linked_queue = LinkedQueue()
        for i in range(n):
            linked_queue.enqueue(i)

        deque_queue = deque(range(n))

        # Đo thời gian lấy hết list bằng pop(0)
        start = timeit.default_timer()
        while list_queue:
            list_queue.pop(0)
        ms_list = (timeit.default_timer() - start) * 1000

        # Đo thời gian lấy hết LinkedQueue bằng dequeue
        start = timeit.default_timer()
        while linked_queue.head is not None:
            linked_queue.dequeue()
        ms_linked = (timeit.default_timer() - start) * 1000

        # Đo thời gian lấy hết deque bằng popleft
        start = timeit.default_timer()
        while deque_queue:
            deque_queue.popleft()
        ms_deque = (timeit.default_timer() - start) * 1000

        results.append((n, ms_list, ms_linked, ms_deque))
    return results


def memory_report(n):
    """Byte của chính cấu trúc khi chứa n số nguyên (không tính các số): (getsizeof(list n phần tử), getsizeof(deque n phần tử))."""
    list_size = sys.getsizeof(list(range(n)))
    deque_size = sys.getsizeof(deque(range(n)))
    return (list_size, deque_size)
