def hash(text):
    h = 7

    for character in text:
        h = h ^ ord(character)
        h = h * 5
        h = h%(2**32)

    return format(h, "08x")

print(hash("Adema got 95 points"))
print(hash("Adema got 35 points"))
print(hash("Adema got 75 points"))
print(hash("Adema got 100 points"))
