class Node:
    def __init__(self,data):
        self.data = data
        self.right = None
        self.left = None

class BST:
    def __init__(self):
        self.root = None

    def Insert(self,key):
        if self.root is None:
            self.root = Node(key)
        else:
            self._insert(self.root,key)

    def _insert(self,current,key):
        if current.data<key :
            if current.right is None:
                current.right = Node(key)
            else :
                self._insert(current.right,key)
        if current.data>key :
                    if current.left is None:
                        current.left = Node(key)
                    else :
                        self._insert(current.left,key)

            
    def search(self,key):
        return self._search(self.root,key)

    def _search(self,current,key):
        if current is None:
            return False
        elif current.data == key:
            return current
        elif current.data>key:
            return self._search(current.left,key)
        elif current.data<key:
             return self._search(current.right,key)

    def deletion(self,key):
        if self.search(key):
            self.root = self._deletion(self.root,key)
        else :
           return False

    def _deletion(self,current,key):
        if current is None:
            return None
        elif current.data == key:
            if  current.left is not None and current.right is None:
               print("deleted")
               return current.left
               
            elif current.right is not None and current.left is None:
                print("deleted")
                return current.right
            elif current.right is None and current.left is None:
                print("deleted")
                return None
            else: 
                successor = current
                
                successor = successor.right
                while successor.left is not None:
                    successor = successor.left
                current.data = successor.data
                current.right = self._deletion(current.right,successor.data)
                
        elif current.data>key:
            current.left = self._deletion(current.left,key)
        elif current.data<key:
            current.right = self._deletion(current.right,key)
        return current


               
               
        


     
          
          






