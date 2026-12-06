#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {95, 82, 67, 58};
    for (int s : scores) {
        if (s >= 90) {
            std::cout << s << " A" << std::endl;
        } else if (s >= 60) {
            std::cout << s << " B" << std::endl;
        } else {
            std::cout << s << " C" << std::endl;
        }
    }
    return 0;
}
