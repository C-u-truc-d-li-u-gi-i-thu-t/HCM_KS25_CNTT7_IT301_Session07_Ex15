"""Lọc bài trùng trong danh sách phát: danh sách liên kết đơn có head, tail, size; mỗi node giữ một mã bài."""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class Playlist:
    """Danh sách liên kết đơn có head, tail, size. Lớp này đã đúng, không cần sửa."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def add_last(self, value):
        node = Node(value)
        if self.head is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self.size += 1

    def to_text(self):
        parts = []
        current = self.head
        while current is not None:
            parts.append(current.value)
            current = current.next
        return " -> ".join(parts + ["None"])


def remove_duplicates(playlist):
    """Bỏ bài trùng bằng hai vòng lặp, giữ lần xuất hiện đầu tiên."""
    removed = 0
    current = playlist.head
    while current is not None:
        runner = current
        while runner.next is not None:
            if runner.next.value == current.value:
                duplicate = runner.next
                runner.next = duplicate.next
                removed += 1
                playlist.size -= 1
                if duplicate is playlist.tail:
                    playlist.tail = runner
            else:
                runner = runner.next
        current = current.next

    if playlist.head is None:
        playlist.tail = None
    else:
        playlist.tail.next = None
    return removed


def remove_duplicates_fast(playlist):
    """Bỏ bài trùng trong một lượt duyệt, dùng set để ghi nhớ mã đã gặp."""
    seen = set()
    removed = 0
    previous = None
    current = playlist.head

    while current is not None:
        if current.value in seen:
            duplicate = current
            current = current.next
            previous.next = current
            playlist.size -= 1
            removed += 1
            if duplicate is playlist.tail:
                playlist.tail = previous
        else:
            seen.add(current.value)
            previous = current
            current = current.next

    if playlist.head is None:
        playlist.tail = None
    else:
        playlist.tail.next = None
    return removed


if __name__ == "__main__":
    # Chạy các bộ dữ liệu phản biện trên cả hai cách cài đặt.
    test_cases = [
        ["A", "A", "A"],
        ["A", "B", "A"],
        ["Q", "Q", "Q", "Q"],
        ["A", "B", "C"],
        ["A"],
        ["X", "Y", "X", "Z", "Y"],
    ]

    for codes in test_cases:
        for name, remove_func in (
            ("two loops", remove_duplicates),
            ("set", remove_duplicates_fast),
        ):
            playlist = Playlist()
            for code in codes:
                playlist.add_last(code)
            removed = remove_func(playlist)
            tail_value = playlist.tail.value if playlist.tail is not None else None
            print(
                f"{name} | {codes} | removed={removed} | {playlist.to_text()} "
                f"| size={playlist.size} | tail={tail_value}"
            )

    for name, remove_func in (
        ("two loops", remove_duplicates),
        ("set", remove_duplicates_fast),
    ):
        playlist = Playlist()
        for code in ["A", "B", "A"]:
            playlist.add_last(code)
        remove_func(playlist)
        playlist.add_last("C")
        print(
            f"{name} | after filter and add C | {playlist.to_text()} "
            f"| size={playlist.size} | tail={playlist.tail.value}"
        )
