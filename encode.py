"""
filename: encode.py

Encodes a message into the vertex weights of a mesh in a .blend file.
"""

import bpy
import os

#
# Configuration
#
FILE_PATH = ""
DIGIT_PLACE = 5 # hundred-thousandths (1e-5)
SCALE = 10 ** DIGIT_PLACE # 100000

# need to map vertices in case overlapping groups
vertices = dict()

# Helper Functions
def set_parity_at_1e5(w: float, want_odd: bool) -> float:
    """
    Make the digit at 10^-5 have the desired parity
    Using SCALE just to keep everything an INT so we dont gotta deal with floats.
    """
    n = int(round(w * SCALE)) # Makes the target be the last digit
    target = 1 if want_odd else 0 # Just discovered turnary in Python so i wanted to try it :)
    if (n & 1) != target:
        # Try the minimal nudge that flips parity without leaving bounds
        # Essentially checking for 9 or 0 here
        if n < SCALE and ((n + 1) & 1) == target:
            n += 1
        elif n > 0 and ((n - 1) & 1) == target:
            n -= 1
        # I Don't see how both of these could fail, but if they do, just leave it

    # Convert back to float, clamp to [0,1]
    # It probably should never go beyond 1 or less than 0, but better safe than sorry
    f = n / SCALE
    if f < 0.0: f = 0.0
    if f > 1.0: f = 1.0
    return f

# obtain filepath of .blend file
while(True):
    FILE_PATH = input("Enter the filename: ") 
    
    # error checking
    if(FILE_PATH[-6:] != ".blend"):
        print("Wrong file extension (.blend only)")
    elif(not os.path.exists(FILE_PATH)):
        print("File does not exist")
    else:
        break

# obtain objects (in the order they want)
OBJ_NAME = input("Enter name of model: ") # 

# obtain message
message = input("Enter the message: ")

# Open File (Not using blender.exe)
bpy.ops.wm.open_mainfile(filepath=FILE_PATH)

# check to make sure the object exists OR is a mesh. If not then redo
obj = bpy.data.objects.get(OBJ_NAME)
if not obj or obj.type != "MESH":
    raise RuntimeError(f"Object '{OBJ_NAME}' not found or not a mesh")


# obtain the vertex groups and vertices
vertex_groups = sorted(obj.vertex_groups, key=lambda g: g.name)
if not vertex_groups:
    raise RuntimeError("Object has no vertex groups")

verts = obj.data.vertices
num_verts = len(verts)

# Seen array so each vertex carries at most one bit
# Helps prevent double encoding since vertices can be in multiple groups
seen = [False] * num_verts

# Precompute group -> list(vertex indices) once (big speedup this way Im p sure)
group_to_verts = {g.index: [] for g in vertex_groups}
for v in verts:
    for gref in v.groups:
        group_to_verts[gref.group].append(v.index)

# Build bitstream, append ESC
bits = (message + chr(27)).encode('utf-8').hex()
bits = bin(int(bits, 16))[2:].zfill(len(bits)*4)

# Disable global undo for performance (many tiny edits). IDK exactly what this does
# Came across this when looking into performance improvements
# Might only be applicable when running the script directly from blender
prefs = bpy.context.preferences
old_undo = prefs.edit.use_global_undo
prefs.edit.use_global_undo = False

# --- ENCODE ---
try:
    bi = 0 # bit index
    for g in vertex_groups:
        if bi >= len(bits):
            break

        vlist = group_to_verts.get(g.index, [])
        if not vlist:
            continue

        for vidx in vlist:
            if bi >= len(bits):
                break
            if seen[vidx]:
                continue
            seen[vidx] = True

            bit = bits[bi]
            bi += 1
            want_odd = (bit == "1")

            # weight for (group, vertex)
            w = g.weight(vidx)

            new_w = set_parity_at_1e5(w, want_odd)
            if new_w != w:
                g.add([vidx], new_w, 'REPLACE')

    print(f"Encoded {bi} bits into '{OBJ_NAME}'.")
finally:
    prefs.edit.use_global_undo = old_undo
    
# then, have something to inform the decoder to decode

# get object index for frame message
obj_index = bpy.data.objects.find(OBJ_NAME)

# create a "test_material" that is unused but is innocuous enough where
# analysis wouldn't yield anything. Attached to the object to decode from.
mat = bpy.data.materials.new("test_material.001")
mat.use_nodes = True
nodes = mat.node_tree.nodes
obj.data.materials.append(mat)


# save the file
bpy.ops.wm.save_as_mainfile(filepath=FILE_PATH)
print("success")



