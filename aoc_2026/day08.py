from dataclasses import dataclass
from math import isqrt


@dataclass
class Parameters:
    seed: str
    start: int
    length: int


Data = Parameters


def parse(text: str) -> Data:
    seed, start, length = (line.split(": ")[1] for line in text.strip().splitlines())
    return Parameters(seed=seed, start=int(start) - 1, length=int(length))


def get_password(parameters: Parameters) -> str:
    word, start, end = parameters.seed, parameters.start, parameters.start + parameters.length
    iteration = 0
    while len(word) < end:
        word += word[iteration : 2 * iteration + 1][::-1]
        iteration += 1
    return word[start:end]


def part1(parameters: Parameters) -> str:
    return get_password(parameters)


def get_password_fast(parameters: Parameters) -> str:
    word, start, end = parameters.seed, parameters.start, parameters.start + parameters.length
    w = len(word)
    # After step n (1-based), the word has length w + sum_{i=1}^n i == w + n*(n+1)//2.
    # So letter at position j was added by step n = (1+isqrt(8*(j-w)+1))//2.
    # Step n adds the block [w+n*(n-1)//2:w+n*(n+1)//2] which comes from word[n-1:2*(n-1)+1][::-1].
    ans = ""
    for j in range(start, end):
        while j >= w:
            n = (1 + isqrt(8 * (j - w) + 1)) // 2
            block_start = w + n * (n - 1) // 2
            word_end = 2 * (n - 1) + 1
            j = word_end - 1 - (j - block_start)
        ans += word[j]
    return ans


def part2(parameters: Parameters) -> str:
    parameters.start += 100000000000000
    return get_password_fast(parameters)
