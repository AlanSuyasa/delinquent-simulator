/* C99 complex numbers for Clang on Windows, whose C runtime's complex.h has only
 * Microsoft's struct types. ReLoq C's resampler needs just these. */
#ifndef CLASSMATES_RELOQ_COMPLEX_H
#define CLASSMATES_RELOQ_COMPLEX_H
#include <math.h>

#define complex _Complex
#define I (__extension__ 1.0iF)

static inline double creal(double _Complex z) { return __real__ z; }
static inline double cimag(double _Complex z) { return __imag__ z; }
static inline double cabs(double _Complex z) { return hypot(__real__ z, __imag__ z); }
static inline double _Complex cexp(double _Complex z)
{
    double m = exp(__real__ z), y = __imag__ z;
    double _Complex r;
    __real__ r = m * cos(y);
    __imag__ r = m * sin(y);
    return r;
}
static inline double _Complex csqrt(double _Complex z)
{
    double x = __real__ z, y = __imag__ z, r = hypot(x, y);
    double _Complex out;
    if (r == 0.0) {
        __real__ out = 0.0;
        __imag__ out = y;
        return out;
    }
    if (x >= 0.0) {
        double t = sqrt(0.5 * (r + x));
        __real__ out = t;
        __imag__ out = y / (2.0 * t);
    } else {
        double t = sqrt(0.5 * (r - x));
        __real__ out = fabs(y) / (2.0 * t);
        __imag__ out = copysign(t, y);
    }
    return out;
}
#endif
