from app.security.password import hash_password, verify_password


password = "MyStrongPassword@123"

# Generate password hash.
hashed_password = hash_password(password)

print("Generated Hash:", hashed_password)

# Verify correct password.
print("Correct password:", verify_password(password, hashed_password))

# Verify incorrect password.
print(
    "Incorrect password:",
    verify_password("WrongPassword@123", hashed_password),
)