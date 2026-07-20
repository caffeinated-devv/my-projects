# Filters
check_length = True
check_english_letter = True
check_special_char = True
check_upper_letter = True
check_exact_username = True
check_swapcase_username = True
check_common_passwords = True
check_leet_speak = True
check_birth_year = True 

# getting data

from getpass import getpass

user_name = input("Please enter your username here: ")
while user_name == "":
    print("Username cannot be empty. Please try again.")
    user_name = input("Please enter your username here: ")

birth_year = input("Please enter your birth year here: ")
while birth_year == "":
    print("Birth year cannot be empty. Please try again.")
    birth_year = input("Please enter your birth year here: ")

password = getpass("Please enter your password here: ")
while password == "":
    print("Password cannot be empty. Please try again.")
    password = input("Please enter your password here: ")

print("\n")

# List of required variables
common_passwords = ["123456", "12345678", "qwerty", "asdfgh", "zxcvbnm", "123456789", "12345", "111111", "password", "admin", "P@s$w0rd"]
special_chars = ["!", "@", "$", "(", ")", "|"]
upper_letters = ["A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z"]
lower_letters = ["a","b","c","d","e","f","g","h","i","j","k","l","m","n","o","p","q","r","s","t","u","v","w","x","y","z"]

password_safety = 9 
tips = []
strengths = [] 


# 1. Check password length
if check_length == True:
    if len(password) <= 8:
        password_safety -= 1
        tips.append("Password should be strictly longer than 8 characters.")
    else:
        strengths.append("Good length! (more than 8 characters)")

# 2. Check if it has an English letter
if check_english_letter == True:
    has_english = False
    for char in password:
        if char in upper_letters or char in lower_letters:
            has_english = True
            break
            
    if has_english == False:
        password_safety -= 1
        tips.append("Password must contain at least one English letter.")
    else:
        strengths.append("Contains English letters.")

# 3. Check if it has a special character
if check_special_char == True:
    has_special = False
    for char in password:
        if char in special_chars:
            has_special = True
            break
            
    if has_special == False:
        password_safety -= 1
        tips.append("Password should contain at least one special character.")
    else:
        strengths.append("Contains special characters.")

# 4. Check if it has an uppercase letter
if check_upper_letter == True:
    has_upper = False
    for char in password:
        if char in upper_letters:
            has_upper = True
            break
            
    if has_upper == False:
        password_safety -= 1
        tips.append("Password should contain at least one uppercase letter.")
    else:
        strengths.append("Contains uppercase letters.")

# 5. Password shouldn't be exactly the username
if check_exact_username == True:
    if password.lower() == user_name.lower():
        password_safety -= 1
        tips.append("Password shouldn't be exactly the same as your username.")
    else:
        strengths.append("Not identical to username.")

# 6. Password shouldn't be the swapcase of username
if check_swapcase_username == True:
    if password == user_name.swapcase():
        password_safety -= 1
        tips.append("Password shouldn't be the swapcase version of your username.")

# 7. Check common passwords list
if check_common_passwords == True:
    if password in common_passwords:
        password_safety -= 1
        tips.append("Don't use common passwords.")
    else:
        strengths.append("Not a common/easily guessed password.")

# 8. Convert special characters to normal letters
if check_leet_speak == True:
    transformed_pass = password.lower()
    transformed_pass = transformed_pass.replace("@", "a")
    transformed_pass = transformed_pass.replace("$", "s")
    transformed_pass = transformed_pass.replace("!", "i")
    transformed_pass = transformed_pass.replace("|", "i")
    transformed_pass = transformed_pass.replace("0", "o")

    if user_name.lower() in transformed_pass:
        password_safety -= 1
        tips.append("Don't use your username by special chrachters inside your password.")
    else:
        strengths.append("Username  is not included in the password.")

# 9. Check if birth year is in password 
if check_birth_year == True:
    if birth_year in password:
        password_safety -= 1
        tips.append("You shouldn't use your birth year in your password.")
    else:
        strengths.append("Doesn't contain your birth year.")

print("Security Score:", password_safety, "/ 9")

if password_safety <= 3:
    print("Security Level: Very Weak")
elif password_safety <= 6:
    print("Security Level: Medium")
else:
    print("Security Level: Strong")

# Print strengths
if len(strengths) > 0:
    print("\nPassword Strengths:")
    for strength in strengths:
        print("+ " + strength)

# Print tips if there are any
if len(tips) > 0:
    print("\nTips to improve:")
    for tip in tips:
        print("- " + tip)