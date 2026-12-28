# Volumetric Display
Halfway through the summer before Junior year I was inspired by mitxela's microsized volumetric display and I wanted to build my own full sized one. I found it mesmorizing that there really were "Holograms" which could display graphics in three dimensions. This would end up becoming a three month project over the summer and into the school year that was the hardest engineering I had ever done, with a dozen iterations, hours of design, my own custom graphics library and pipeline, utilizing thousands of lines of code. But the end product is still my favorite robot I have ever made, its ability to display faccinating 3D graphics is amazing to see after so much challenging development. 

Commercial volumetric displays exist, but can be incredibly expensive, my goal was to make something with performance for under $150, which I have never seen anyone do for so cheap. To do this, I eventually decided to go with an esp32, a cheap brushless motor and controller, and a 64x64 pixel matrix. The premise of this type of volumetric display is that we take a screen, and spin it around very fast (750 rpm to be exact!), then, by only displaying one slice at a time very very fast, the human persistance of vision will create a full 3D model which can be viewed from any angle. 

I got started as I always do with mechanical design, and spent a few hours coming out with the first design, which succesfuly spun!

![First Iteration](og.mp4)

As you might notice, there is quite a bit of vibration, because in order for this to work, the mount hardware needs to be off center. This would end up being the main problem that required 3 chasis iterations, 6 upper encasement iterations, and so much time trying to balance it. My plan was to balance this by embeding U.S. Quarters as counterbalances to the off center display, but it took me many tries to get this idea into reality. Here are some images of how those iterations developed: 

![Iterations](iterations.png)
![CAD Explosed](cad.mp4)
![CAD without Base](cad.png)

During this same time, I was managing the electronics. Since there are 20 wires going up to the display, my only choice was to mount the microcontroller on the spinning part itself, meaning a slip ring and what seemed like hundreds of soldered connections were needed to carry all the power and information up to the computer and display. Originaly I was actually going to use a Teensy instead of an ESP32 for the microcontroller, but only after buying it, did I realize that there was virtually no support for display drivers on the teensy, meaning I had no choice but to switch over to the less powerful ESP32. 

![Base Wiring](wiring.png)
![ESP32 Wiring](wiring2.png)
![Lone Display](lone.mp4)

Finally after ironing out all these wiring and mechanical difficulties, I ended up with a holographic sphere! The sphere required almost no code because all of the rotational slices are the exact same. So with the mechanical and electrical done, it was time to move onto programming. With my extensive background in programming, I knew this was a part I could excell at. I developed a platform with two main parts: The display driver and its related parts run on Core 0 and actually run the screen itself, the challenge here was making them highly optomized to do 750 rpm and 100 updates per rotation, meaning 1250 updates per second! Core 1 runs a full library to run voxel based animations, I explored other representation teqniques buch chose voxels because of their unique ability to fully represent the 3D insides and outsides of any object. I created my own linear algebra library, and then used it to create a library for translating and rotating Solid objects as well as particles through a Particle Manager. While the animations handler writes to the world, the display driver reads from it and updates the display at incredible speeds, meaning some double buffer support was neccesary to prevent interaction issues. 


![Code Structure](code.jpg)

This was one of my only codebases in a few months that had effectivly zero AI code, and this was not by choice: I tried using AI on some of the parts, but it seemd to have a lot of trouble understanding how the hardware interacted and what the microcontroller limitations were. After three weeks of programming, I finally had a volumetric display, and got to spend a few fun days using my flexible libraries to create cool animations, which are shown bellow

(Note: The flickering in these videos does not show up when watching in person and is a result of the camera not fully capturing the persistance of vision effect)
![Dinosaur](dino.mp4)
![Rocket](rocket.mp4)
![Planet](planet.mp4)
![Hello](hello.mp4)
![Cube](cube.mp4)
![Plane](plane.mp4)

It was so amazing when I finaly was able to put my work up on my shelf and let it run, seeing my orignal idea from almost 3 months earlier in reality. 

## Source Code 
Since the code is one of the coolest parts of this project, I also included publicly have the codebase [on my github here](https://github.com/NavLot26/volumetric_display)
