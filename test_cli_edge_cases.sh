#!/bin/bash
# CLI Edge Case Tests
# Tests various edge cases and error conditions

echo "🧪 Nexus Roller CLI Edge Case Tests"
echo "===================================="
echo ""

CLI="python3 -m nexus_roller"  # Use module form to avoid PATH issues
PASS=0
FAIL=0

run_test() {
    local desc="$1"
    local cmd="$2"
    local expected_exit="$3"

    echo -n "Test: $desc ... "
    eval "$cmd" >/dev/null 2>&1
    actual_exit=$?

    if [ "$actual_exit" -eq "$expected_exit" ]; then
        echo "✓ PASS"
        ((PASS++))
    else
        echo "✗ FAIL (exit $actual_exit, expected $expected_exit)"
        ((FAIL++))
    fi
}

echo "=== Valid Inputs ==="
run_test "Roll 10 dice" "$CLI 10 --explode n" 0
run_test "Roll 1 die" "$CLI 1 --explode n" 0
run_test "Roll 100 dice" "$CLI 100 --explode n" 0
run_test "Fast mode" "$CLI 10 --mode fast --explode n" 0
run_test "Smart mode" "$CLI 10 --mode smart --explode n" 0
run_test "Exact mode" "$CLI 10 --mode exact --explode n" 0
run_test "Strict mode" "$CLI 5 --mode strict --explode n" 0
run_test "With seed" "$CLI 10 --seed 42 --explode n" 0
run_test "JSON output" "$CLI 10 --format json --explode n" 0
run_test "Quiet mode" "$CLI 10 --quiet --explode n" 0
run_test "Explode always" "$CLI 10 --explode y" 0
run_test "Never explode" "$CLI 10 --explode n" 0
run_test "Custom threshold 12" "$CLI 10 --threshold 12 --explode n" 0
run_test "Threshold 5" "$CLI 10 --threshold 5 --explode n" 0
run_test "Dice injection" "$CLI --dice '10,9,8,7,6,5,4,3,2,1' --explode n" 0

echo ""
echo "=== Simulation Mode ==="
run_test "Simulate 100 trials" "$CLI 10 --simulate 100 --explode n" 0
run_test "Simulate with explode" "$CLI 8 --simulate 100 --explode y" 0
run_test "Simulate with target" "$CLI 8 --simulate 100 --explode n --target 5" 0
run_test "Simulate with histogram" "$CLI 8 --simulate 100 --explode n --hist" 0
run_test "Simulate JSON output" "$CLI 8 --simulate 100 --explode n --format json" 0

echo ""
echo "=== Edge Cases (Valid) ==="
run_test "Threshold 1" "$CLI 10 --threshold 1 --explode n" 0
run_test "Threshold 100 (fast mode)" "$CLI 20 --threshold 100 --mode fast --explode n --quiet" 0
run_test "Large pool (200 dice)" "$CLI 200 --mode fast --explode n --quiet" 0

echo ""
echo "=== Error Cases (Should Fail) ==="
run_test "Zero dice" "$CLI 0 --explode n" 2
run_test "Negative dice" "$CLI -- -5 --explode n" 2
run_test "Invalid mode" "$CLI 10 --mode invalid --explode n" 2
run_test "Invalid explode" "$CLI 10 --explode maybe" 2
run_test "Invalid threshold (0)" "$CLI 10 --threshold 0 --explode n" 2
run_test "Invalid threshold (101)" "$CLI 10 --threshold 101 --explode n" 2
run_test "Invalid dice injection" "$CLI --dice '10,11,12' --explode n" 2
run_test "Invalid dice format" "$CLI --dice 'abc' --explode n" 2
run_test "Sim without dice count" "$CLI --simulate 100 --explode n" 2
run_test "Sim with ask explode" "$CLI 10 --simulate 100 --explode ask" 2
run_test "Sim with dice injection" "$CLI --dice '10,9,8' --simulate 100 --explode n" 2
run_test "Target without simulate" "$CLI 10 --target 5 --explode n" 2
run_test "Hist without simulate" "$CLI 10 --hist --explode n" 2

echo ""
echo "=== Edge Cases (Unusual but Valid) ==="
run_test "No-color flag" "$CLI 10 --no-color --explode n" 0
run_test "Long timeout" "$CLI 10 --timeout 10.0 --explode n" 0
run_test "Very short timeout" "$CLI 10 --timeout 0.001 --mode exact --explode n" 0
run_test "Seed 0" "$CLI 10 --seed 0 --explode n" 0
run_test "Negative seed" "$CLI 10 --seed -12345 --explode n" 0

echo ""
echo "=== Summary ==="
TOTAL=$((PASS + FAIL))
echo "Passed: $PASS/$TOTAL"
echo "Failed: $FAIL/$TOTAL"
echo ""

if [ $FAIL -eq 0 ]; then
    echo "✅ All tests passed!"
    exit 0
else
    echo "❌ Some tests failed"
    exit 1
fi
