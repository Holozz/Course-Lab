def longest_repeated_substring(text: str) -> str:
    """返回最长的非重叠重复子串。并列时取首次出现最靠前的。"""
    n = len(text)
    best_start = 0
    best_length = 0

    for gap in range(1, n):
        matched_length = 0
        for right in range(gap, n):
            left = right - gap
            if text[left] != text[right]:
                matched_length = 0
                continue

            # 两处匹配的下标相差 gap，长度不能超过 gap。
            matched_length = min(matched_length + 1, gap)
            start = left - matched_length + 1
            if matched_length > best_length or (
                matched_length == best_length and start < best_start
            ):
                best_length = matched_length
                best_start = start

    return text[best_start : best_start + best_length]


if __name__ == "__main__":
    try:
        text = input()
    except EOFError:
        text = ""
    print(longest_repeated_substring(text))
