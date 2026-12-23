from uuid import uuid5,NAMESPACE_URL
def uid(r):
 return str(uuid5(NAMESPACE_URL,'SKB-70754-R1/'+r))
