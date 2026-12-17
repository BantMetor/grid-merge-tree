#include "grid_merge.hpp"
#include <iostream>
int main() {
    gmt::Tree t({1,3,0,2}, {10,20,30,40});
    t.apply({0,3,0,2}, {2,1});   // weights now 21,20,61,40
    t.apply({2,4,1,4}, {0,5});   // assign 5 to the last point
    std::cout << t.sum({0,4,0,4}) << "\n"; // 107
}
