# Builds the two frozen observers with their own Makefiles into this study's build directory, a
# second optimization level of the renewal observer for reverse traversal, and the fixture harness.
CXX ?= c++
CXXFLAGS ?= -O2 -Wall -Wextra -Wpedantic -Werror
BUILD ?= $(abspath ../../build/strip-lattice)
VM = ../../src

.PHONY: all population renewal renewal-O0 fixtures test
all: population renewal renewal-O0 fixtures
population:
	$(MAKE) -C ../lattice-size-01 BUILD="$(BUILD)/population"
renewal:
	$(MAKE) -C ../fetch-renewal-01 BUILD="$(BUILD)/renewal"
renewal-O0:
	$(MAKE) -C ../fetch-renewal-01 BUILD="$(BUILD)/renewal-O0" CXXFLAGS="-O0 -Wall -Wextra -Wpedantic -Werror"
fixtures: $(BUILD)/fixtures
# The included observer's main is renamed and never called. Without the name main it loses the
# implicit return at its end, so that one warning is disabled for the harness only.
$(BUILD)/fixtures: fixtures.cpp ../lattice-size-01/study.cpp $(VM)/vm.cpp $(VM)/vm.hpp
	mkdir -p "$(BUILD)"
	$(CXX) $(CXXFLAGS) -Wno-return-type -std=c++20 -I$(VM) $(VM)/vm.cpp fixtures.cpp -o "$@"
test: fixtures
	$(BUILD)/fixtures
