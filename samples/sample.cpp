#include <iostream>
#include <vector>
#include <algorithm>

int add(int a, int b) {
    return a + b;
}

int main() {
    std::vector<int> nums = {3, 1, 2};
    std::sort(nums.begin(), nums.end());
    int s = add(1, 2);
    std::cout << s << std::endl;
    return 0;
}
