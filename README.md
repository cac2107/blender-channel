This document will provide usage instructions. This program was made using Python 3, and tested on Windows 11. It is highly recommended that any testers use the same OS and version of Python.

# Setup

You will need Blender 4.5.3 installed on your system.

This is a Python program using the libraries in the "requirements.txt" file. Use `pip install -r requirements.txt` to install the required packages.

It is highly recommended that Blender is added to the PATH variable on Windows for simplicity when running the program from a command prompt.
- On our machines, the environment variable was set to "C:\Program Files\Blender Foundation\Blender 4.5"
- This may differ for your system, be sure to verify.

# How to encode/decode

In order to run the program, it is recommended that you are in the same directory as the .blend file you wish to encode/decode from, and the encode/decode.py files. This is the simplest and causes the least headache.

Open a command prompt and navigate to the directory of the .blend file.

To encode, run this command and follow all instructions:
- `blender --background --python encode.py`

To decode, run this command and follow all instructions:
- `blender --background --python decode.py`

When selecting an object to embed in, you must pick a mesh (triangle logo).

For simplicity's sake, you may simply use the provided .blend file (goalkeeper_catch_test.blend) with this object name (Beta_Surface)

# Covert Channel Explanation

This covert channel leverages the vertices of a mesh in a .blend file environment. A lot of research has been done on things like the XYZ coordinates of a vertex to embed messages, but to our knowledge, no research has leveraged the weight of a vertex to embed messages. 

A vertex weight determines how much a vertex "pulls" on the mesh/object (in other words, how much it can distort the model). With miniscule changes to that weight, a message can be hidden without detection. This relies on the file not having an original copy to compare to, but Blender does not record whether a vertex weight was changed for later analysis.

Our program takes the 5th decimal place of a vertex weight to embed a bit (using modulo 2 on the decimal place to indicate a 1 or a 0). Since meshes can have tens of thousands of vertices, extremely long messages can be embedded in the vertex weights of a mesh.

When our program finishes embedding the secret message, the shared secret between sender/receiver will be a specific material created by the sender.

The sender will create a default material with the name "test_material.001" attached to the mesh to decode, which signals to the receiver that there is a message in that mesh. In Blender, it is not uncommon for a single mesh to have multiple materials, and it isn't uncommon for anyone to leave around some test materials that never had any effect (especially if the file is a "work in progress" of sorts). It's innocuous enough to exist on its own. Furthermore, "test_material.001" is not the default name of a newly created material, so it is highly unlikely this would clash with any other materials.

While this material being attached to the specific mesh to decode from might be suspicious, there is nothing indicating what might have been changed or altered. By itself, it has only default values, and the only lead is that it's attached to the mesh. It wouldn't indicate anything about vertex weights or anything.

The decoder will promptly delete the material after decoding.

# Other Information

The .blend file is set up for you to play with it as you wish. At the bottom is a timeline. Use the play/rewind buttons to see the animation.

Source for model and animation: [https://www.mixamo.com](https://www.mixamo.com/) (goalkeeper catch)