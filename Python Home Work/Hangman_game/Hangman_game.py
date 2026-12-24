import random

words = ["python", "computer", "programming",
         "robot", "machine", "keyboard"]

word = random.choice(words)
guessed_letters = set()
attempts = 6

print("Welcome to Hangman!")

while attempts > 0:

    display = ""

    for letter in word:
        if letter in guessed_letters:
            display += letter + " "
        else:
            display += "_ "

    print("\nWord:", display)
    print("Remaining attempts:", attempts)

    if all(letter in guessed_letters for letter in word):
        print("Congratulations! You won!")
        break

    guess = input("Enter a letter: ").lower()

    if len(guess) != 1 or not guess.isalpha():
        print("Enter only one letter!")
        continue

    if guess in guessed_letters:
        print("You already guessed this letter!")
        continue

    guessed_letters.add(guess)

    if guess in word:
        print("Correct!")
    else:
        print("Wrong!")
        attempts -= 1

else:
    print("\nGame Over!")
    print("The word was:", word)