import math


def cacheBuilder(sets):
    cache = []
    for i in range(sets):
        cache.append([])
    return cache

nominalSize = int(input("nominalSize (bytes): "))
numWords = int(input("words per block: "))
mappingPolicy = input("mapping policy (DM or SA): ")

if mappingPolicy == "SA":
     ways = int(input("blocks per set: "))
else:
     ways = 1

blockSize = numWords * 4
numBlocks = nominalSize // blockSize #added integer division to avoid floats
numSets = numBlocks // ways #added integer division to avoid floats

offset = int(math.log2(blockSize))
index = int(math.log2(numSets)) #index will be log2(sets) b/c ways = 1 for DM and numSets = numBlocks / ways
tag = 32-index-offset

realSize = nominalSize + numBlocks * ((tag+1) / 8)

# changed to normal print, println is part of java
print("numBlocks = "+ str(numBlocks) )
print("numSets = "+ str(numSets) )
print("(offset, index, tag) =" + "("+str(offset)+","+str(index)+","+str(tag)+")" )
print("realSize = "+ str(realSize) )

#part 3
cache = cacheBuilder(numSets)
history = [] #stores each access

# creates an infinite loop till break
while True:
    print("Options")
    print("1. Enter word address")
    print("2. Clear the cache")
    print("3. Exit")
    choice = input("Choice: ")

    if choice == "1":
        wordAddress = int(input("wordAddress: "))
        blockOffset = wordAddress % numWords #position of word in block
        blockAddress = wordAddress // numWords #Groups words together in a specific block address
        setAddress = blockAddress % numSets  # index into cache list

        # for hits check if the block address for the word address is already in the set.
        if blockAddress in cache[setAddress]:
            status = "Hit"
            wayIndex = cache[setAddress].index(blockAddress) #specific block holding the data
        else:
            status = "Miss"
            # Remove the oldest block if set is full but no hit
            if len(cache[setAddress]) >= ways:
                cache[setAddress].pop(0)
            cache[setAddress].append(blockAddress)
            wayIndex = len(cache[setAddress]) - 1 #specific block holding the data

        location = "Set " + str(setAddress) + ", Way " + str(wayIndex) + ", Word Offset " + str(blockOffset)
        print("Result: " + status + "\nLocation: " + location)

        #Save to the history and print
        history.append([wordAddress, status, location])
        print("Table:")
        print("Word Address, Result, and Cache Location")
        for row in history:
            print(str(row[0]) + " , " + row[1] + " , " + row[2])

    # Clear the cache
    elif choice == "2":
        cache = cacheBuilder(numSets)
        history.clear()
        print("Cache cleared!")

    # Leave the loop
    elif choice == "3":
        break






