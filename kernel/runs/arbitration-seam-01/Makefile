# Builds patched copies of the reference VM and of the two frozen observers into this study's build
# directory: directional-rules-01's frozen patches first, then this study's. The reference sources and
# every earlier study are read, never changed.
#   dr/                 kernel/src/vm.{hpp,cpp} and both observers with directional-rules-01's patches
#   vm/                 dr/vm.{hpp,cpp} with vm.{hpp,cpp}.patch (the rank form)
#   population/study    dr/population.cpp with population.cpp.patch (--arbitration)
#   renewal/study       dr/renewal.cpp with renewal.cpp.patch (--arbitration)
#   renewal-O0/study    the same at -O0, for reverse traversal
#   controls            rule controls, hashes and identity harnesses on the patched VM
#   controls-v1         the hash lines of controls.cpp on the reference VM
CXX ?= c++
CXXFLAGS ?= -O2 -Wall -Wextra -Wpedantic -Werror
O0FLAGS = -O0 -Wall -Wextra -Wpedantic -Werror
BUILD ?= $(abspath ../../build/arbitration-seam)
VM = ../../src
DRS = ../directional-rules-01
DR = $(BUILD)/dr
PV = $(BUILD)/vm

.PHONY: all test
.SECONDARY:
all: $(BUILD)/population/study $(BUILD)/renewal/study $(BUILD)/renewal-O0/study $(BUILD)/controls $(BUILD)/controls-v1
$(DR)/vm.%: $(VM)/vm.% $(DRS)/vm.%.patch
	mkdir -p "$(@D)"
	patch -s -o "$@" "$<" < "$(DRS)/vm.$*.patch"
$(DR)/population.cpp: ../lattice-size-01/study.cpp $(DRS)/population.cpp.patch
	mkdir -p "$(@D)"
	patch -s -o "$@" "$<" < "$(DRS)/population.cpp.patch"
$(DR)/renewal.cpp: ../fetch-renewal-01/study.cpp $(DRS)/renewal.cpp.patch
	mkdir -p "$(@D)"
	patch -s -o "$@" "$<" < "$(DRS)/renewal.cpp.patch"
$(PV)/vm.%: $(DR)/vm.% vm.%.patch
	mkdir -p "$(@D)"
	patch -s -o "$@" "$<" < "vm.$*.patch"
$(BUILD)/population/study.cpp: $(DR)/population.cpp population.cpp.patch
	mkdir -p "$(@D)"
	patch -s -o "$@" "$<" < population.cpp.patch
$(BUILD)/renewal/study.cpp: $(DR)/renewal.cpp renewal.cpp.patch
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
