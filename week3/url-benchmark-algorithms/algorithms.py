from collections import deque


def binary_search(items: list[int], target: int) -> int:
    left = 0
    right = len(items) - 1

    while left <= right:
        middle = (left + right) // 2
        if items[middle] == target:
            return middle
        if items[middle] < target:
            left = middle + 1
        else:
            right = middle - 1

    return -1


def merge_sort(items: list[int]) -> list[int]:
    if len(items) <= 1:
        return items

    middle = len(items) // 2
    left = merge_sort(items[:middle])
    right = merge_sort(items[middle:])

    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result


def is_balanced(text: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []

    for char in text:
        if char in "([{":
            stack.append(char)
        elif char in pairs:
            if not stack or stack.pop() != pairs[char]:
                return False

    return len(stack) == 0


def bfs(graph: dict[str, list[str]], start: str) -> list[str]:
    visited = {start}
    order = [start]
    queue = deque([start])

    while queue:
        node = queue.popleft()
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                order.append(neighbor)
                queue.append(neighbor)

    return order


def two_sum(numbers: list[int], target: int) -> tuple[int, int] | None:
    seen = {}

    for i, number in enumerate(numbers):
        need = target - number
        if need in seen:
            return (seen[need], i)
        seen[number] = i

    return None


def test_binary_search() -> None:
    items = [1, 3, 5, 7, 9, 11]
    assert binary_search(items, 7) == 3
    assert binary_search(items, 1) == 0
    assert binary_search(items, 11) == 5
    assert binary_search(items, 4) == -1
    assert binary_search([], 1) == -1


def test_merge_sort() -> None:
    assert merge_sort([5, 2, 9, 1, 5, 6]) == [1, 2, 5, 5, 6, 9]
    assert merge_sort([]) == []
    assert merge_sort([1]) == [1]
    assert merge_sort([3, 2, 1]) == [1, 2, 3]


def test_is_balanced() -> None:
    assert is_balanced("()[]{}")
    assert is_balanced("{[()()]}")
    assert is_balanced("")
    assert not is_balanced("(]")
    assert not is_balanced("(()")
    assert not is_balanced("())")


def test_bfs() -> None:
    graph = {
        "A": ["B", "C"],
        "B": ["D"],
        "C": ["D", "E"],
        "D": ["F"],
        "E": [],
        "F": [],
    }
    assert bfs(graph, "A") == ["A", "B", "C", "D", "E", "F"]
    assert bfs(graph, "E") == ["E"]


def test_two_sum() -> None:
    assert two_sum([2, 7, 11, 15], 9) == (0, 1)
    assert two_sum([3, 2, 4], 6) == (1, 2)
    assert two_sum([1, 2, 3], 100) is None


if __name__ == "__main__":
    test_binary_search()
    test_merge_sort()
    test_is_balanced()
    test_bfs()
    test_two_sum()
    print("All tests passed")
