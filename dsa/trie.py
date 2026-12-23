class TrieNode:
    def __init__(self):
        self.children = {}
        self.paths = []

class Trie:
    """Trie index for fast filename-prefix lookup."""
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word, path):
        node = self.root
        for char in word.casefold():
            node = node.children.setdefault(char, TrieNode())
        node.paths.append(path)

    def search_prefix(self, prefix):
        node = self.root
        for char in prefix.casefold():
            if char not in node.children:
                return []
            node = node.children[char]
        found = []
        def collect(current):
            found.extend(current.paths)
            for child in current.children.values():
                collect(child)
        collect(node)
        return found
