# Latest news

*Newest first. Each entry is written when something happens and is not updated
afterwards, except to fix a mistake, which will be marked as a fix. The working notes
behind every number are in the repository's
[STATUS.md](../STATUS.md).*

---

## 30 November 2026: we heard the Aleutians M7.4, 4,814 km away

**At 03:07:41 UTC on 30 November (7:07 pm on the 29th, Pacific time), a magnitude 7.4
earthquake struck under the sea in the Rat Islands, at the far western end of
Alaska's Aleutian chain. Eight minutes and two seconds later its P wave reached a
garage in Santa Rosa, and this station recorded it.** It is the second earthquake
from beyond the continent that the station has heard. The first was the
[M7.7 in Panama](/range#teleseism) in October. That one is still the farthest, at
5,409 km.

The Aleutians quake was a shallow one, 10 km deep, on the boundary where the Pacific
plate dives under the North American plate. It shook a remote stretch of ocean.
Within half an hour there were aftershocks of M6.0 and M5.6, and smaller ones followed
for the rest of the day. (Source: the
[USGS event page](https://earthquake.usgs.gov/earthquakes/eventpage/us6000uee5).)

### What a P wave is

An earthquake sends out several kinds of wave at once, and they travel at different
speeds.

- **P waves** ("primary") are compressional: the rock is squeezed and stretched along
  the direction the wave is travelling, like a push along a Slinky. They are the
  fastest waves and the first to arrive. They are also the only ones that travel
  through solids and liquids alike, so they can cross any part of the planet.
- **S waves** ("secondary") are shear waves: the rock moves side to side, across the
  direction of travel. They are slower, and liquids cannot carry them.
- **Surface waves** stay near the surface instead of going through the deep Earth.
  At great distances they carry most of a big earthquake's energy, but they are slow
  and they roll at long periods, with one wave every 20 seconds or more.

Our station records ground velocity in one direction, straight up and down. A P wave
coming up from deep below pushes the ground nearly vertically, which is exactly the
motion this sensor measures.

### How it got here

![A cross-section of the Earth showing the earthquake in the Aleutians at the top, Santa Rosa 43 degrees of arc away, and three curved paths between them: P, which dives about 1,000 km into the mantle and arrives first at 8 minutes 2 seconds; PP, which bounces once off the surface on the way and arrives at 10 minutes 42 seconds; and PcP, which reflects off the top of the core and arrives at 10 minutes 50 seconds.](/catches/teleseism-2026-11-30-raypaths.png){: .plot style="max-width:540px;margin:0 auto"}

The P wave did not travel along the surface. It went down. Rock gets stiffer with
depth, and the wave goes faster in stiffer rock, so its path bends: down into the
mantle, bottoming out about **1,040 km below the surface**, and curving back up to
reach us from below. Along that path it averaged about 10 km/s, roughly
36,000 km/h, and covered 4,814 km of surface distance in 8 minutes 2 seconds.

Two other versions of the same wave followed it: **PP**, which reflected once off the
underside of the surface halfway along, and **PcP**, which went all the way down to the
Earth's core and reflected off it. The arrival times on the diagram are from the
standard Earth model (iasp91), not from our record. Our record agrees with the P time.

### Why only the low notes arrived

An earthquake this size shakes the ground at the source across a wide range of
frequencies, from a slow heave lasting minutes to a sharp buzz at tens of hertz.
Very little of that range survives a trip through the mantle.

Rock is not perfectly elastic. Every time it flexes, it turns a little of the wave's
energy into heat. The loss is roughly a fixed fraction **per cycle**, so a 10 Hz wave,
which flexes the rock ten times as often as a 1 Hz wave, loses energy ten times as fast
over the same trip. Seismologists describe the loss for a trip like this with a single
number, t\*. A typical value for teleseismic P is about one second. With that value,
after 8 minutes in the mantle:

| frequency | fraction of the amplitude that survives |
|---|---|
| 0.5 Hz | about 1 in 5 |
| 1 Hz | about 1 in 23 |
| 2 Hz | about 1 in 500 |
| 5 Hz | about 1 in 7 million |
| 10 Hz | effectively none (1 in 10<sup>13</sup>) |

So what reached Santa Rosa was a low hum between about half a hertz and two hertz.
Our own measurements show the same cutoff. Relative to the minute before, the
ground got **2.5×** louder between 1 and 2 Hz, **1.1×** between 2 and 5 Hz (barely a
change), and **not at all** between 5 and 15 Hz. That last band is where the station
normally hunts for local earthquakes, and there the Aleutians quake left no trace.

### The sensor is bad at 1 Hz, and this was loud enough anyway

The sensor is a geophone: a magnet, a coil, and a spring. The coil hangs on the
spring around the magnet, and when the ground moves, the magnet moves with it while
the coil lags behind, which generates a voltage. Ours resonates at **4.5 Hz**. Above
that frequency it is fully sensitive. Below it, the spring is stiff enough to drag the
coil along with the ground, so less relative motion is left to measure. The
sensitivity falls with the **square** of frequency. At 1 Hz this geophone is down to
about **5%** of its best. At the 20-second period of the surface waves, it is down to
about 0.02%.

There is a second problem. The station's electronics have a faint hum of their own, at
about 1.01 Hz this week, right in the middle of the band the P wave arrived in. We
remove it with a notch filter (0.98–1.10 Hz), which also throws away any of the
earthquake's energy in that slice.

The P wave cleared both problems. In the band from 0.5 to 1.6 Hz, with the hum
notched out, the ground was **3.49×** its usual level for the minute after the P wave
arrived. To check that this was not ordinary noise, we took the same measurement every
two minutes for the rest of the day, 377 times, leaving out the hour around the
earthquake. **All but one stayed at or below 1.14×.** The exception, the stray value at
2.03× in the chart below, was not noise either. It was another earthquake; see the
postscript.

![Three panels. Top: our filtered trace over about 13 minutes, a steady band of background noise from the moment of the earthquake until the predicted P arrival 8 minutes 2 seconds later, where it thickens sharply. Middle: loudness in 10-second steps relative to background, for this station and for BK.HOPS, a broadband station 60 km north. Both rise in the same 10 seconds at P, HOPS to about 20 times and this station to about 3.5 times, and fall back together. Bottom: a histogram of the same measurement taken every two minutes through the day, clustered around 1, with the value at the Aleutians P wave, 3.49, far to the right. One other value, at 2.03, sits between them; it is the P wave of an M6.8 in Mexico ten hours later.](/catches/teleseism-2026-11-30-m7.4.png){: .plot}

This was also a test. After Panama we chose that band and that notch by looking at the
Panama record, and a filter chosen on one example can fit that example and nothing
else. The Aleutians quake came from a different direction, across a different stretch
of the planet, and we did not change the filter for it. It worked.

### What the professional stations saw

**BK.HOPS**, a research broadband station run by the Berkeley Seismological Laboratory
60 km north of us at Hopland, recorded the P wave in the same 10 seconds we did, at
**9.4×** its background. Its loudness rose and fell with ours (correlation 0.84),
which rules out a truck passing the garage at an unlucky moment. A broadband seismometer is
built to be sensitive down to periods of minutes, so HOPS also recorded what we cannot:
the surface waves, about 20 minutes after the P wave, at roughly **11,000×** its
background between 10 and 33 seconds of period.

The USGS located the earthquake using P-wave arrival times from 82 stations around
the world. Its location and magnitude are what this page uses.

### What the Raspberry Shakes saw

![Left: sensitivity against frequency for a Raspberry Shake and for this station. Both are flat above 5 Hz. Below that, ours falls steeply while the Shake's stays flat down to about 0.7 Hz, so at 1 Hz the Shake keeps about 80 percent of its sensitivity and we keep about 5 percent. Right: the P wave's loudness relative to background for 14 Raspberry Shakes within 63 km, between 3.2 and 15.8 times; this station at 3.5 times, second from the bottom; and BK.HOPS at 9.4 times.](/catches/teleseism-2026-11-30-neighbours.png){: .plot}

A [Raspberry Shake](https://raspberryshake.org/) is a hobby seismograph, a Raspberry
Pi with a geophone, much like this station. Thousands of them stream to a public
network, so we asked that network for every Shake within about 65 km that was running
that evening. There were **fourteen**, the nearest about 4 km away, and we ran the
identical test on each.

**All fourteen recorded the P wave, at 3.2× to 15.8× their background (median 7.5×).
This station, at 3.5×, came second from the bottom.**

The left panel shows the main reason. A Shake uses the same kind of 4.5 Hz geophone,
but its electronics boost the low frequencies to make up for the spring. Its published
response stays flat down to about 0.7 Hz, so at 1 Hz it keeps about 80% of its
sensitivity, against our 5%. The Shakes also have no 1 Hz hum to cut out. How much of
the gap is the electronics and how much is each house's own background noise, we have
not separated. Being quiet at 1 Hz depends on where you are as well as what you built.

The same boost lets the Shakes record the surface waves, at 70× to 1,000× their
background, which this station cannot do at all:

![Two panels comparing BK.HOPS, the Raspberry Shake 4 km away, and this station. Left, the P wave between 0.5 and 1.6 Hz, each trace scaled to its own peak: all three are quiet before P and burst at the arrival, with ours showing the most background noise beforehand. Right, periods of 10 to 33 seconds over half an hour: HOPS and the Shake both show the surface waves building from about 11 minutes after P, while our trace is an unchanging wobble of its own background throughout.](/catches/teleseism-2026-11-30-three-views.png){: .plot}

The ranking is fair, and it is no cause for gloom. This station was built for local
earthquakes, between 1 and 15 Hz, where the bare geophone is at its best and where
those same electronics would buy little. Hearing anything at all from 4,800 km away
is something we said in August could not be done. A geophone-only station that wanted
to do better at teleseisms would need the same low-frequency boost the Shake has,
and a comparison like this one is how we would find out whether it helped.

*Raspberry Shake data: network AM, Raspberry Shake S.A., used under its open-data
terms. Shakes are named here by station code only. They are in people's homes.*

### Postscript: Mexico, ten hours later

At 13:36 UTC the same day, an **M6.8** struck 145 km deep under Chiapas, Mexico,
**3,739 km** away. Its P wave arrived at 13:42:28, and in the same band it was **1.89×**
background. With both earthquakes' hours left out, the largest of 303 ordinary windows
that day was 1.14×. HOPS rose in step (correlation 0.69). That makes three
teleseisms, two of them on the same day. It is also the smallest of the three. In
October, an M6.6 aftershock in Panama, 5,409 km away, was too faint to detect. A
deeper, closer M6.8 was not.
