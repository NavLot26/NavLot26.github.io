# 3D Rendering Engine
In the summer before 9th grade, I wrote a custom real time software 3D rendering engine. I used Javidx9's tutorial for the basic rendering pipeline, but the code differs substantially since I had to write my own custom algorithms for efficient rendering in python. After months of iteration, the final product had the ability to render graphics from OBJ models as well as textures on those models using point based and directional lighting. 

Initally, I wrote an engine that simply renders a spinning cube. (While it may seem basic, there is a lot of math going on under the hood here that I spent hours deriving and understanding)
![Version 1](v1.mp4)

Next, I added OBJ reading functiality, allowing me to replace the cube with any 3D model I found online. Here is a spitfire I found from opengameart.org
![Version 2](v2.mp4)

Next I added clipping, in which I cut triangles that leave the viewport. While this might not seem like a big difference, it is key to efficient and correct rendering. Here you can see the clipping with the artificial margins on the sides of the window. 
![Version 3](v3.mp4)

Lastly, the biggest jump was to add texture rendering, which has very complicated math and data embeding. Unfortunalty, python was too slow to reasonably render textures, so I can only provide a photo and not a moving video
![Version 4](v4.png)

Throughout the whole process, a key pillar of my development was to ensure I understood not only the code, but the underlying math and linear algebra. I ended up writing a cumulative explanation paper linked [here](https://drive.google.com/file/d/1cRFuNEq9D6Zp0XJ0sFWZR_jL2lo5hpkP/view?usp=sharing) which explains and derives the underlying math. 


## Source code
[Here is the github repository for this project](https://github.com/NavLot26/software_3d_renderer)


