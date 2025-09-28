input = input("Enter your plain text: ")
input = input.upper().replace(" ", "")
input = [input[i:i+2] for i in range(0, len(input), 2)]
print(f'First input: {input}')
for i in range(len(input)):
    count = 0
    for char in input[i]:
        if char:
            count+=1
    if count == 1:
        input[i] = input[i] + 'X'


print(f'Second input: {input}')