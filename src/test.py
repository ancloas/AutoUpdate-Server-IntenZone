from packaging import version

print(version.parse("1.0.0.dev1") < version.parse("1.0.0a1"))   # True
print(version.parse("1.0.0a1")   < version.parse("1.0.0b1"))   # True
print(version.parse("1.0.0b1")   < version.parse("1.0.0rc1"))  # True
print(version.parse("1.0.0rc1")  < version.parse("1.0.0"))     # True
print(version.parse("1.0.0")     < version.parse("1.0.0.post1")) # True