# Ball Balancing Platform
I was inspired by Aaed Musa's ball balancing platform, and wanted to build my own last summer. I set a goal to finish the entire project in just three weeks, so I had to focus! I chose a design which uses a esp32 camera mounted in the bottom level for the control algorithm, and then servos mounted in an upper level for the power. After about 4 hours of CAD, I got this design which I think is pretty neat and asthetic!
![CAD](cad.mp4)

When I got home from vacation, I printed all of the parts and put it together. There was quite a bit of wiring but it worked out.
![Wiring](wiring.png)

Next I spent hours deriving the matricies and math that is needed here. I ended up going with a pipeline where I use a derived rotation matrix to find the final positions of each carrying arm, and then I convert to 2D kinimatics and do angle math to find the angle the servo needs to be at in order to acheive that goal position. 

I spent an entire week trying to deal with a bug where the camera wasnt correctly detecting the position of the red ball. I finally realized only after hours of debuging that there was a byte order difference in the RGB in the camera buffer and what my algorithm was expecting. At last, I got something that began to work and started tunning the PID algorithm. In the beginning, my tunning was not all set up, and I had to use a flashlight :)
![At first](first.mp4)

This was the only robot I have ever built where the first version of almost all the parts worked perfectly on the first try, and I didnt have to reprint almost any major parts. Once I had the normal mode tuned, I decided to take advantage of the button pannel I added in CAD. I added other modes, like crazy balancing, triangle drawing, and even a jump mode!
![Final](final.mp4)

In the end this project was super fun to make and program, and it was so satisfying when the robot could finally balance the ball! 

