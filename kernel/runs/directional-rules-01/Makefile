# Builds patched copies of the reference VM and of the two frozen observers into this study's build
# directory. The reference sources are read, never changed.
#   vm/                 kernel/src/vm.{hpp,cpp} with vm.{hpp,cpp}.patch (the three frames)
#   population/study    lattice-size-01/study.cpp with population.cpp.patch (--frames)
#   renewal/study       fetch-renewal-01/study.cpp with renewal.cpp.patch (--frames)
#   renewal-O0/study    the same at -O0, for reverse traversal
#   controls            rule controls and mirror-identity harness on the patched VM
#   controls-v1         the hash lines of controls.cpp on the reference VM
CXX ?= c++
CXXFLAGS ?= -O2 -Wall -Wextra -Wpedantic -Werror
O0FLAGS = -O0 -Wall -Wextra -Wpedantic -Werror
BUILD ?= $(abspath ../../build/directional-rules)
VM = ../../src
PV = $(BUILD)/vm

.PHONY: all test
all: $(BUILD)/population/study $(BUILD)/renewal/study $(BUILD)/renewal-O0/study $(BUILD)/controls $(BUILD)/controls-v1
$(PV)/vm.%: $(VM)/vm.% vm.%.patch
	mkdir -p "$(@D)"
	patch -s -o "$@" "$<" < "vm.$*.patch"
$(BUILD)/population/study.cpp: ../lattice-size-01/study.cpp population.cpp.patch
	mkdir -p "$(@D)"
	patch -s -o "$@" "$<" < population.cpp.patch
$(BUILD)/renewal/study.cpp: ../fetch-renewal-01/study.cpp renewal.cpp.patch
	mkdir -p "$(@D)"
	patch -s -o "$@" "$<" < renewal.cpp.patch
$(BUILD)/population/study: $(BUILD)/population/study.cpp $(PV)/vm.cpp $(PV)/vm.hpp
	$(CXX) $(CXXFLAGS) -std=c++20 -I$(PV) $(PV)/vm.cpp $(BUILD)/population/study.cpp -o "$@"
$(BUILD)/renewal/study: $(BUILD)/renewal/study.cpp $(PV)/vm.cpp $(PV)/vm.hpp
	$(CXX) $(CXXFLAGS) -std=c++20 -I$(PV) $(PV)/vm.cpp $(BUILD)/renewal/study.cpp -o "$@"
$(BUILD)/renewal-O0/study: $(BUILD)/renewal/study.cpp $(PV)/vm.cpp $(PV)/vm.hpp
	mkdir -p "$(@D)"
	$(CXX) $(O0FLAGS) -std=c++20 -I$(PV) $(PV)/vm.cpp $(BUILD)/renewal/study.cpp -o "$@"
$(BUILD)/controls: controls.cpp $(PV)/vm.cpp $(PV)/vm.hpp
	$(CXX) $(CXXFLAGS) -std=c++20 -I$(PV) $(PV)/vm.cpp controls.cpp -o "$@"
$(BUILD)/controls-v1: controls.cpp $(VM)/vm.cpp $(VM)/vm.hpp
	mkdir -p "$(@D)"
	$(CXX) $(CXXFLAGS) -DTIDE_V1 -std=c++20 -I$(VM) $(VM)/vm.cpp controls.cpp -o "$@"
test: all
	$(BUILD)/controls
