PYTHON ?= python3
CC ?= gcc
HOST_CFLAGS = -std=c11 -O2 -Wall -Wextra -Werror -pedantic -Ifirmware/include

.PHONY: test host clean
host:
	mkdir -p build/host
	$(CC) $(HOST_CFLAGS) -shared -fPIC firmware/src/wearable.c -o build/host/libwearable.so
test: host
	$(PYTHON) -m unittest discover -s firmware/tests -v
	$(PYTHON) experiments/host_validation.py
clean:
	rm -rf build
