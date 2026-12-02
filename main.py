import math


def cacheBuilder (sets):
    cache = []
    for i in range(sets):
        cache.append([])
    return cache

nominalSize = int(input("nominalSize (bytes): "))
numWords = int(input("words per block: "))
mappingPolicy = input("mapping policy (DM or SA): ")

if mappingPolicy == "SA":
     ways = input("blocks per set: ")
else:
     ways = 1

blockSize = numWords * 4
numBlocks = nominalSize / blockSize
numSets = numBlocks / ways

offset = int(math.log2(blockSize))
index = math.log2(numSets) #index will be log2(sets) b/c ways = 1 for DM and numSets = numBlocks / ways
tag = 32-index-offset

realSize = nominalSize + numBlocks((tag+1)/8)

println("numBlocks = "+ str(numBlocks) )
println("numSets = "+ str(numSets) )
println("(offset, index, tag) =" + "("+offset+","+index+","+tag+")" )
println("realSize = "+ str(realSize) )

cache = cacheBuilder(numSets)


wordAddress = int(input("wordAddress: "))
blockAddress = (wordAddress/ways)
setAddress = blockAddress%numSets  #index into cache list
data = [blockAddress, ]

#for hits check if the block address for the word address is already in the set.




