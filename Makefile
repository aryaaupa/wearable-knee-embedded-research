PYTHON ?= python3
CC ?= gcc
HOST_CFLAGS = -std=c11 -O2 -Wall -Wextra -Werror -pedantic -Ifirmware/include

.PHONY: test host clean test-stream audit-derived
host:
	mkdir -p build/host
	$(CC) $(HOST_CFLAGS) -shared -fPIC firmware/src/wearable.c -o build/host/libwearable.so
test: host
	$(PYTHON) -m unittest discover -s firmware/tests -v
	$(PYTHON) experiments/host_validation.py
clean:
	rm -rf build

# Data-free verification of the new streaming wrapper and derived artifacts.
test-stream:
	CC="$(CC)" $(PYTHON) clinical_study/tests/test_stream.py
	mkdir -p build/stream-host
	$(CC) -std=c11 -O1 -g -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -fno-sanitize-recover=all -Iclinical_study/embedded clinical_study/embedded/knee_affine.c clinical_study/embedded/knee_stream.c clinical_study/tests/stream_smoke.c -o build/stream-host/smoke
	ASAN_OPTIONS=detect_leaks=0 build/stream-host/smoke

audit-derived:
	$(PYTHON) clinical_study/scripts/audit_derived.py --check
	$(PYTHON) clinical_study/tests/test_audit_derived.py
