# Magnetic Levitator
Durring thanks giving of Junior Year, I was looking for a minor project I could get done in a few weeks and was inspired by a levitating stand my phsics teacher had, so I decded to build one myself. The disign was quite, simple, only requiring a few parts, so I CADed the entire thing within two school days.

![CAD](cad.mp4)

Despite being much simpler than my Volumetric Display project, this actually had a more complex electrical diagram because I was dealing with a coil and had to have many minor electical components placed around the main circuit to protect the controller and other components from voltage spikes. I spent a few hours researching and coming up with a minimal, yet flexible wiring diagram. 

![Wiring Diagram](diagram.png)


Over thanksgiving vacation, I spent about 6 hours across two days wiring the whole thing together, since I opted to not use pins on almost any of the components, there was quite a bit of soldering! 

![Wiring](wiring.png)

Next came the hard part. going into the project I didn't realize how challenging it would be to tune the PID algorithm meant to keep the object levitating, and I spent 4 days of programming repeatedly fialing to keep it in the air. But, through these struggles I began seeing imrovement, and finally after dozens of hours, I got the object to levitate for the first time. 

![First Levitation](first.mp4)

Getting this to work involved fitting a curve in desmos to calculate the hall sensor's bias when the coil is powered, using a past lookup table for longer derivative measurements, and accounting for the lag of the coil as the magnetic field exponentialy aproaches its commanded power. 

![Code](code.png)

Once I tuned the algorithm to the best I could get it, I spent an hour cadding some other cool objects to levitate, like a sphere, a rocketship, and a spinner (which can spin for 20 minutes because of the near frictionless levitation)

![All Objects](objects.mp4)

Overall this project was a fun little thing to spend a few weeks on durring a lull in my agressive Junior year schedule, before I spent winter break planning a much larger and more intense project to come! 


