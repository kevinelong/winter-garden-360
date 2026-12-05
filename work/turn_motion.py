import math
period=1080;segments=16
def pitch_key(n):
    a=2*math.pi*n/period;s=math.sin(a);c=math.cos(a)
    value=.31-.055*(1-c)-.083*s*s+.025*s**3
    slope=(-.055*s-.166*s*c+.075*s*s*c)*2*math.pi/period
    return value,slope
def pitch_at(n):
    step=period/segments;n=n%period;i=math.floor(n/step);t=n/step-i
    a,da=pitch_key(i*step);b,db=pitch_key((i+1)*step)
    return (2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*step*da+(-2*t**3+3*t*t)*b+(t**3-t*t)*step*db
