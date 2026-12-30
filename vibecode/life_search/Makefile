CFLAGS = -O3 -march=native
all: beside rescue streams react
%: %.c life.h tile.h
	$(CC) $(CFLAGS) $< -o $@
clean:
	rm -f beside rescue streams react
