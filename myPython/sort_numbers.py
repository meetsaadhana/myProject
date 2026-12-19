try:
    numbers = [
        int(value.strip())
        for value in input("Enter numbers separated by commas: ").split(",")
    ]
except ValueError:
    print("Please enter valid integers separated by commas.")
else:
    print("Ascending order:", ", ".join(map(str, sorted(numbers))))
    print("Descending order:", ", ".join(map(str, sorted(numbers, reverse=True))))
