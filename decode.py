"""
filename: decode.py

Decodes a message embedded in the vertex weights of a mesh in a .blend file.
"""

import bpy
import os
from mathutils import *
from math import *
import random

# setup
FILE_PATH = ""

# obtain filepath of .blend file
while(True):
    FILE_PATH = input("Enter the filename: ") #"./SSJ_SonGoku.blend"
    
    # error checking
    if(FILE_PATH[-6:] != ".blend"):
        print("Wrong file extension (.blend only)")
    elif(not os.path.exists(FILE_PATH)):
        print("File does not exist")
    else:
        break
        
# open the file
bpy.ops.wm.open_mainfile(filepath=FILE_PATH)

# check that the specific "test_material.001" is present.
mat = bpy.data.materials.get("test_material.001")

if (not mat):
    print("No message to be decoded")
    exit()

# find our object
obj = None 

for o in bpy.data.objects:
    if o.type == 'MESH':
        if "test_material.001" in o.data.materials:
            obj = o

# need to map vertices in case overlapping groups
vertices = dict()

# groups
vertex_groups = []

# check to make sure it's a mesh
if(obj and obj.type == "MESH"):
    # get groups and vertices
    vertex_groups = sorted(obj.vertex_groups, key=lambda g: g.name)
    vertices_list = obj.data.vertices
    
    # create dictionary of vertices for O(1) check access, if 1 then already adjusted
    for vertex in vertices_list:
        vertices[vertex.index] = 0
# if it's not a mesh, quit
else:
    print("nope lol")
    quit()
    
# decoding portion

message = ""
done = False
byte = ""
count = 0

# now, decode the message that lies in the weights. 
for group in vertex_groups:
    # get the group index and all vertices its associated with
    group_index = group.index
    print(group_index)
    vertices_in_group = [v for v in obj.data.vertices if group_index in [g.group for g in v.groups]]
    
    # go through each vertex. Until the escape sequence is found
    for vertex in vertices_in_group:
        # check that this vertex hasn't been checked
        if(vertices[vertex.index] > 0):
            continue
            
        # make sure this vertex never gets checked again
        vertices[vertex.index] += 1
        
        # weight_str = f"{group.weight(vertex.index):.8f}"  # always 8 decimals
        # decimal_index = weight_str.find(".")
        # digit_after_decimal = weight_str[decimal_index + 5]  # guaranteed to exist
        # bit = str(int(digit_after_decimal) % 2)

        # ADDITION
        w = group.weight(vertex.index)
        n = int(round(w * 1e5)) # Does a deterministic round to the 10^-5 place
        bit = n & 1 # Parity of the digit. Basically same as %2 but supposedly faster
            
        # append to the byte string
        byte += str(bit)
        count += 1
        
        # check that the byte is long enough to append to the message
        if(len(byte) == 8):
            ascii_char = int(byte,2)
            
            if(ascii_char == 27):
                done = True
                break
            else:
                message += chr(ascii_char)
                
            byte = ""
        
    if(done):
        break
# print the message
print(f"The decrypted message is: {message}")

# delete the material
bpy.data.materials.remove(mat, do_unlink=True)

# Remove empty material slots
for i in reversed(range(len(obj.material_slots))):
    if obj.material_slots[i].material is None:
        obj.active_material_index = i
        bpy.ops.object.material_slot_remove()

# save the file
bpy.ops.wm.save_as_mainfile(filepath=FILE_PATH)
print("success")


