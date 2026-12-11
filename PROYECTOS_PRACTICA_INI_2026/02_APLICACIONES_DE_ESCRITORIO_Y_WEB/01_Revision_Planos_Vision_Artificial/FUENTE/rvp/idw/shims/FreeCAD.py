# -*- coding: utf-8 -*-
"""Shim de FreeCAD para ejecutar los lectores de InventorLoader sin FreeCAD.

Solo implementa lo que usan los lectores de segmentos (y lo que se evalúa al importar los
módulos): Vector, Vector2d, Matrix, Rotation, Placement, BoundBox, Console, ParamGet,
ConfigGet y el espacio de nombres Base. Las fórmulas siguen el código C++ de FreeCAD
(Base/Vector3D.cpp, Matrix.cpp, Rotation.cpp, Placement.cpp) para que los resultados sean
los mismos. Se registra en sys.modules como 'FreeCAD' desde rvp/idw/__init__.py.
"""
import math
import sys
import types

_EPS = sys.float_info.epsilon      # std::numeric_limits<double>::epsilon()
_DMAX = sys.float_info.max

ActiveDocument = None
GuiUp = 0


class FreeCADError(Exception):
    """Equivalente a Base.FreeCADError."""


def _num(v):
    """Conversión como el formato 'd' de PyArg_ParseTuple (acepta int, float, __float__, __index__)."""
    if type(v) is float:
        return v
    if isinstance(v, (str, bytes, bytearray)) or not (hasattr(type(v), '__float__') or hasattr(type(v), '__index__')):
        raise TypeError("must be real number, not %s" % type(v).__name__)
    return float(v)


def _es_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) or (
        not isinstance(v, (str, bytes, bytearray, Vector, Matrix, Rotation, Placement))
        and (hasattr(type(v), '__float__') or hasattr(type(v), '__index__')))


def _g(v):
    """Formato de std::ostream por defecto (precisión 6), igual a '%g'."""
    return '%g' % v


# --------------------------------------------------------------------------------- Vector
class Vector(object):
    """Base.Vector: vector 3D de doubles."""
    __slots__ = ('_x', '_y', '_z')
    __hash__ = None   # como en FreeCAD: no es hashable

    def __init__(self, *args):
        n = len(args)
        if n == 0:
            self._x = self._y = self._z = 0.0
            return
        if n == 1:
            a = args[0]
            if type(a) is tuple:
                if len(a) != 3:
                    raise ValueError("Expected sequence of size 3")
                self._x, self._y, self._z = float(a[0]), float(a[1]), float(a[2])
                return
            if isinstance(a, Vector):
                self._x, self._y, self._z = a._x, a._y, a._z
                return
            if not _es_num(a) and hasattr(a, '__len__') and hasattr(a, '__getitem__'):
                if len(a) != 3:          # FreeCAD 1.x acepta cualquier secuencia de 3 números
                    raise ValueError("Expected sequence of size 3")
                self._x, self._y, self._z = float(a[0]), float(a[1]), float(a[2])
                return
        if n > 3:
            raise TypeError("Either three floats, tuple or Vector expected")
        try:
            vals = [_num(a) for a in args] + [0.0] * (3 - n)
        except TypeError:
            raise TypeError("Either three floats, tuple or Vector expected")
        self._x, self._y, self._z = vals

    # --- atributos
    @property
    def x(self): return self._x
    @x.setter
    def x(self, v): self._x = _num(v)

    @property
    def y(self): return self._y
    @y.setter
    def y(self, v): self._y = _num(v)

    @property
    def z(self): return self._z
    @z.setter
    def z(self, v): self._z = _num(v)

    @property
    def Length(self):
        return math.sqrt(self._x * self._x + self._y * self._y + self._z * self._z)

    @Length.setter
    def Length(self, value):
        ln = self.Length
        if ln < _EPS:
            raise FreeCADError("Cannot set length of null vector")
        val = _num(value) / ln
        self._x *= val
        self._y *= val
        self._z *= val

    # --- representación
    def __repr__(self):
        return "Vector (%r, %r, %r)" % (self._x, self._y, self._z)
    __str__ = __repr__

    def __reduce__(self):
        return (Vector, (self._x, self._y, self._z))

    # --- secuencia
    def __len__(self):
        return 3

    def __getitem__(self, i):
        t = (self._x, self._y, self._z)
        if isinstance(i, slice):
            return t[i]
        if not isinstance(i, int):
            raise TypeError("sequence index must be integer, not '%s'" % type(i).__name__)
        if i < 0:
            i += 3
        if i < 0 or i > 2:
            raise IndexError("index out of range")
        return t[i]

    def __setitem__(self, i, v):
        if i < 0:
            i += 3
        if i == 0: self._x = _num(v)
        elif i == 1: self._y = _num(v)
        elif i == 2: self._z = _num(v)
        else: raise IndexError("index out of range")

    def __iter__(self):
        return iter((self._x, self._y, self._z))

    # --- aritmética
    def __add__(self, o):
        if not isinstance(o, Vector):
            return NotImplemented
        return Vector(self._x + o._x, self._y + o._y, self._z + o._z)

    def __sub__(self, o):
        if not isinstance(o, Vector):
            return NotImplemented
        return Vector(self._x - o._x, self._y - o._y, self._z - o._z)

    def __neg__(self):
        return Vector(-self._x, -self._y, -self._z)

    def __pos__(self):
        return Vector(self._x, self._y, self._z)

    def __abs__(self):
        return Vector(abs(self._x), abs(self._y), abs(self._z))

    def __mul__(self, o):
        if isinstance(o, Vector):
            return self._x * o._x + self._y * o._y + self._z * o._z
        if _es_num(o):
            f = float(o)
            return Vector(self._x * f, self._y * f, self._z * f)
        return NotImplemented

    def __rmul__(self, o):
        if _es_num(o):
            f = float(o)
            return Vector(self._x * f, self._y * f, self._z * f)
        return NotImplemented

    def __truediv__(self, o):
        if not _es_num(o):
            return NotImplemented
        f = float(o)
        if f == 0.0:
            raise ZeroDivisionError("Division by zero")
        return Vector(self._x / f, self._y / f, self._z / f)

    def __mod__(self, o):   # producto vectorial, como en FreeCAD
        if not isinstance(o, Vector):
            return NotImplemented
        return self.cross(o)

    def __eq__(self, o):
        if not isinstance(o, Vector):
            return NotImplemented
        return (math.fabs(self._x - o._x) <= _EPS and math.fabs(self._y - o._y) <= _EPS
                and math.fabs(self._z - o._z) <= _EPS)

    def __ne__(self, o):
        r = self.__eq__(o)
        return r if r is NotImplemented else not r

    def __lt__(self, o):
        raise TypeError("no ordering relation is defined for Vector")
    __le__ = __gt__ = __ge__ = __lt__

    # --- métodos
    def _sqr(self):
        return self._x * self._x + self._y * self._y + self._z * self._z

    def add(self, v):
        return Vector(self._x + v.x, self._y + v.y, self._z + v.z)

    def sub(self, v):
        return Vector(self._x - v.x, self._y - v.y, self._z - v.z)

    def negative(self):
        return Vector(-self._x, -self._y, -self._z)

    def multiply(self, f):
        f = _num(f)
        self._x *= f
        self._y *= f
        self._z *= f
        return self

    def scale(self, x, y, z):
        self._x *= _num(x)
        self._y *= _num(y)
        self._z *= _num(z)
        return self

    def dot(self, v):
        return self._x * v.x + self._y * v.y + self._z * v.z

    def cross(self, v):
        return Vector(self._y * v.z - self._z * v.y,
                      self._z * v.x - self._x * v.z,
                      self._x * v.y - self._y * v.x)

    def normalize(self):
        ln = self.Length
        if ln < _EPS:
            raise FreeCADError("Cannot normalize null vector")
        if ln != 1.0:
            self._x /= ln
            self._y /= ln
            self._z /= ln
        return self

    def getAngle(self, v):
        l1 = self.Length
        l2 = v.Length
        if l1 <= _EPS or l2 <= _EPS:
            return float('nan')
        d = self.dot(v)
        d /= l1
        d /= l2
        if d <= -1.0:
            return math.pi
        if d >= 1.0:
            return 0.0
        return math.acos(d)

    def isEqual(self, v, tol):
        dx = self._x - v.x
        dy = self._y - v.y
        dz = self._z - v.z
        return (dx * dx + dy * dy + dz * dz) <= _num(tol) * _num(tol)

    def isParallel(self, v, tol):
        a = self.getAngle(v)
        if math.isnan(a):
            return False
        return a <= tol or math.pi - a <= tol

    def isNormal(self, v, tol):
        a = self.getAngle(v)
        if math.isnan(a):
            return False
        return math.fabs(math.pi / 2.0 - a) <= tol

    def isOnLineSegment(self, start, end):
        ab = end - start
        ac = self - start
        if ab.cross(ac).Length > _EPS:
            return False
        d = ab.dot(ac)
        if d < 0:
            return False
        if d > ab._sqr():
            return False
        return True

    def distanceToPoint(self, p):
        dx = self._x - p.x
        dy = self._y - p.y
        dz = self._z - p.z
        return math.sqrt(dx * dx + dy * dy + dz * dz)

    def distanceToLine(self, base, direction):
        return math.fabs(direction.cross(self - base).Length / direction.Length)

    def distanceToLineSegment(self, p1, p2):
        dirv = p2 - p1
        lineToMe = self - p1
        if dirv._sqr() == 0.0:
            return p1 - self
        t = dirv.dot(lineToMe) / dirv._sqr()
        if t < 0.0:
            return p1 - self
        if t > 1.0:
            return p2 - self
        return (p1 + dirv * t) - self

    def distanceToPlane(self, base, normal):
        return (self - base).dot(normal) / normal.Length

    def projectToLine(self, point, line):
        r = line * ((point.dot(line)) / line._sqr()) - point
        self._x, self._y, self._z = r._x, r._y, r._z
        return self

    def projectToPlane(self, base, normal):
        t = Vector(normal)
        t = t * ((self - base).dot(t) / t._sqr())
        r = self - t
        self._x, self._y, self._z = r._x, r._y, r._z
        return self


# ------------------------------------------------------------------------------- Vector2d
class Vector2d(object):
    """Base.Vector2d (como en FreeCAD: sin comparación por valor ni división, length() es método)."""
    __slots__ = ('_x', '_y')

    def __init__(self, *args):
        if len(args) == 1 and isinstance(args[0], Vector2d):
            self._x, self._y = args[0]._x, args[0]._y
            return
        if len(args) > 2:
            raise TypeError("Vector2d expects up to two floats")
        vals = [_num(a) for a in args] + [0.0] * (2 - len(args))
        self._x, self._y = vals

    @property
    def x(self): return self._x
    @x.setter
    def x(self, v): self._x = _num(v)

    @property
    def y(self): return self._y
    @y.setter
    def y(self, v): self._y = _num(v)

    def length(self):
        return math.sqrt(self._x * self._x + self._y * self._y)

    def __repr__(self):
        return "Vector2 (%r, %r)" % (self._x, self._y)
    __str__ = __repr__

    def __reduce__(self):
        return (Vector2d, (self._x, self._y))

    def __len__(self): return 2
    def __getitem__(self, i): return (self._x, self._y)[i]
    def __iter__(self): return iter((self._x, self._y))

    def __add__(self, o):
        if not isinstance(o, Vector2d): return NotImplemented
        return Vector2d(self._x + o._x, self._y + o._y)

    def __sub__(self, o):
        if not isinstance(o, Vector2d): return NotImplemented
        return Vector2d(self._x - o._x, self._y - o._y)

    def __neg__(self):
        return Vector2d(-self._x, -self._y)

    def __mul__(self, o):
        if isinstance(o, Vector2d):
            return self._x * o._x + self._y * o._y
        if _es_num(o):
            return Vector2d(self._x * float(o), self._y * float(o))
        return NotImplemented

    def __rmul__(self, o):
        if _es_num(o):
            return Vector2d(self._x * float(o), self._y * float(o))
        return NotImplemented

    def normalize(self):
        ln = self.length()
        if ln > 0.0:
            self._x /= ln
            self._y /= ln

    def distance(self, o):
        return math.hypot(self._x - o.x, self._y - o.y)

    def getAngle(self, o):
        return math.atan2(o.y, o.x) - math.atan2(self._y, self._x)


# --------------------------------------------------------------------------------- Matrix
_NOMBRES_A = ['A%d%d' % (i, j) for i in range(1, 5) for j in range(1, 5)]
_IDENT = (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)


def _mat_mul(a, b):
    r = [0.0] * 16
    for i in range(4):
        for j in range(4):
            r[4 * i + j] = (a[4 * i] * b[j] + a[4 * i + 1] * b[4 + j]
                            + a[4 * i + 2] * b[8 + j] + a[4 * i + 3] * b[12 + j])
    return r


class Matrix(object):
    """Base.Matrix: matriz 4x4 de doubles (por filas, A11..A44)."""
    __slots__ = ('_m',)
    __hash__ = None

    def __init__(self, *args):
        if len(args) == 1 and isinstance(args[0], Matrix):
            self._m = list(args[0]._m)
            return
        if args and all(isinstance(a, Vector) for a in args):
            if len(args) not in (3, 4):
                raise TypeError("Matrix expects 3 or 4 vectors")
            m = list(_IDENT)
            for c, v in enumerate(args):   # vectores = columnas
                m[c], m[4 + c], m[8 + c] = v.x, v.y, v.z
            self._m = m
            return
        if len(args) > 16:
            raise TypeError("Matrix expects up to 16 floats")
        m = list(_IDENT)
        for k, a in enumerate(args):
            m[k] = _num(a)
        self._m = m

    def __getattr__(self, name):
        if name in _NOMBRES_A:
            return self._m[_NOMBRES_A.index(name)]
        raise AttributeError("'Matrix' object has no attribute '%s'" % name)

    def __setattr__(self, name, value):
        if name in _NOMBRES_A:
            self._m[_NOMBRES_A.index(name)] = _num(value)
        elif name == 'A':
            vals = [_num(v) for v in value]
            if len(vals) != 16:
                raise ValueError("Matrix.A expects 16 floats")
            self._m = vals
        else:
            object.__setattr__(self, name, value)

    @property
    def A(self):
        return tuple(self._m)

    def __repr__(self):
        m = self._m
        return "Matrix (%s)" % ",".join(
            "(%s)" % ",".join(_g(m[4 * i + j]) for j in range(4)) for i in range(4))
    __str__ = __repr__

    def __reduce__(self):
        return (Matrix, tuple(self._m))

    def __eq__(self, o):
        if not isinstance(o, Matrix):
            return NotImplemented
        return all(math.fabs(a - b) <= _EPS for a, b in zip(self._m, o._m))

    def __ne__(self, o):
        r = self.__eq__(o)
        return r if r is NotImplemented else not r

    def __add__(self, o):
        if not isinstance(o, Matrix): return NotImplemented
        return Matrix(*[a + b for a, b in zip(self._m, o._m)])

    def __sub__(self, o):
        if not isinstance(o, Matrix): return NotImplemented
        return Matrix(*[a - b for a, b in zip(self._m, o._m)])

    def __mul__(self, o):
        if isinstance(o, Matrix):
            return Matrix(*_mat_mul(self._m, o._m))
        if isinstance(o, Vector):
            return self.multVec(o)
        if _es_num(o):
            return Matrix(*[a * float(o) for a in self._m])
        return NotImplemented

    def __getitem__(self, i):
        if not isinstance(i, int):
            raise TypeError("index must be integer")
        if i < 0:
            i += 4
        if i < 0 or i > 3:
            raise IndexError("index out of range")
        return Vector(self._m[4 * i], self._m[4 * i + 1], self._m[4 * i + 2])

    def multiply(self, o):
        if isinstance(o, Matrix):
            return Matrix(*_mat_mul(self._m, o._m))
        if isinstance(o, Vector):
            return self.multVec(o)
        raise TypeError("Matrix or Vector expected")

    def multVec(self, v):
        m = self._m
        x, y, z = v.x, v.y, v.z
        return Vector(m[0] * x + m[1] * y + m[2] * z + m[3],
                      m[4] * x + m[5] * y + m[6] * z + m[7],
                      m[8] * x + m[9] * y + m[10] * z + m[11])

    def unity(self):
        self._m = list(_IDENT)

    def isUnity(self, tol=0.0):
        return all(math.fabs(a - b) <= tol for a, b in zip(self._m, _IDENT))

    def transpose(self):
        m = self._m
        self._m = [m[4 * j + i] for i in range(4) for j in range(4)]

    def transposed(self):
        r = Matrix(self)
        r.transpose()
        return r

    def determinant(self):
        m = self._m

        def det3(a, b, c, d, e, f, g, h, i):
            return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
        return (m[0] * det3(m[5], m[6], m[7], m[9], m[10], m[11], m[13], m[14], m[15])
                - m[1] * det3(m[4], m[6], m[7], m[8], m[10], m[11], m[12], m[14], m[15])
                + m[2] * det3(m[4], m[5], m[7], m[8], m[9], m[11], m[12], m[13], m[15])
                - m[3] * det3(m[4], m[5], m[6], m[8], m[9], m[10], m[12], m[13], m[14]))

    def determinant3(self):
        m = self._m
        return (m[0] * (m[5] * m[10] - m[6] * m[9]) - m[1] * (m[4] * m[10] - m[6] * m[8])
                + m[2] * (m[4] * m[9] - m[5] * m[8]))

    def _inversa(self):
        if math.fabs(self.determinant()) <= _EPS:
            raise FreeCADError("Cannot invert singular matrix")
        a = [self._m[4 * i:4 * i + 4] + [1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]
        for c in range(4):   # Gauss-Jordan con pivote parcial
            p = max(range(c, 4), key=lambda r: abs(a[r][c]))
            a[c], a[p] = a[p], a[c]
            piv = a[c][c]
            a[c] = [v / piv for v in a[c]]
            for r in range(4):
                if r != c and a[r][c] != 0.0:
                    f = a[r][c]
                    a[r] = [vr - f * vc for vr, vc in zip(a[r], a[c])]
        return [a[i][4 + j] for i in range(4) for j in range(4)]

    def inverse(self):
        return Matrix(*self._inversa())

    def invert(self):
        self._m = self._inversa()

    def move(self, *args):
        v = args[0] if len(args) == 1 else Vector(*args)
        self._m[3] += v.x
        self._m[7] += v.y
        self._m[11] += v.z

    def scale(self, *args):
        if len(args) == 1 and isinstance(args[0], Vector):
            s = args[0]
        elif len(args) == 1:
            s = Vector(args[0], args[0], args[0])
        else:
            s = Vector(*args)
        c = list(_IDENT)
        c[0], c[5], c[10] = s.x, s.y, s.z
        self._m = _mat_mul(c, self._m)

    def _rot(self, eje, ang):
        s, c = math.sin(ang), math.cos(ang)
        r = list(_IDENT)
        if eje == 0:
            r[5], r[6], r[9], r[10] = c, -s, s, c
        elif eje == 1:
            r[0], r[2], r[8], r[10] = c, s, -s, c
        else:
            r[0], r[1], r[4], r[5] = c, -s, s, c
        self._m = _mat_mul(r, self._m)

    def rotateX(self, ang): self._rot(0, _num(ang))
    def rotateY(self, ang): self._rot(1, _num(ang))
    def rotateZ(self, ang): self._rot(2, _num(ang))

    def col(self, i):
        return Vector(self._m[i], self._m[4 + i], self._m[8 + i])

    def row(self, i):
        return Vector(self._m[4 * i], self._m[4 * i + 1], self._m[4 * i + 2])


# ------------------------------------------------------------------------------- Rotation
class Rotation(object):
    """Base.Rotation: cuaternión (x, y, z, w) normalizado, más el eje y el ángulo tal como se dieron.

    Como en FreeCAD 1.x: Rotation(eje, ángulo) conserva el eje sin normalizar (RawAxis) y el ángulo
    sin reducir (Angle); el cuaternión usa el ángulo reducido a [0, 2π). Al fijar el cuaternión,
    eje y ángulo se recalculan conservando la longitud del eje anterior (Rotation::evaluateVector).
    """
    __slots__ = ('_q', '_eje', '_ang')
    __hash__ = None

    def __init__(self, *args):
        n = len(args)
        self._q = [0.0, 0.0, 0.0, 1.0]
        self._eje = Vector(0.0, 0.0, 1.0)
        self._ang = 0.0
        if n == 0:
            return
        if n == 1:
            a = args[0]
            if isinstance(a, Rotation):
                self._fijar(*a._q)
            elif isinstance(a, Matrix):
                self._desde_matriz(a)
            elif isinstance(a, (tuple, list)) and len(a) == 4:
                self._fijar(*[_num(v) for v in a])
            else:
                raise TypeError("Rotation constructor accepts: (), (Rotation), (Matrix), (x,y,z,w), "
                                "(Vector, angle), (yaw, pitch, roll), (Vector, Vector)")
        elif n == 2 and isinstance(args[0], Vector) and isinstance(args[1], Vector):
            self._desde_vectores(args[0], args[1])
        elif n == 2 and isinstance(args[0], Vector):
            self._eje_angulo(args[0], math.radians(_num(args[1])))
        elif n == 3 and all(_es_num(a) for a in args):
            self.setYawPitchRoll(*args)
        elif n == 4 and all(_es_num(a) for a in args):
            self._fijar(*[_num(a) for a in args])
        else:
            raise TypeError("Rotation constructor accepts: (), (Rotation), (Matrix), (x,y,z,w), "
                            "(Vector, angle), (yaw, pitch, roll), (Vector, Vector)")

    # --- internos (nombres de Base/Rotation.cpp entre paréntesis)
    def _clonar(self):
        r = Rotation()
        r._q = list(self._q)
        r._eje = Vector(self._eje)
        r._ang = self._ang
        return r

    def _fijar(self, x, y, z, w):          # setValue(q0, q1, q2, q3): normalize + evaluateVector
        ln = math.sqrt(x * x + y * y + z * z + w * w)
        if ln > 0.0:
            x, y, z, w = x / ln, y / ln, z / ln, w / ln
        self._q = [x, y, z, w]
        self._evaluar()

    def _evaluar(self):                     # evaluateVector
        x, y, z, w = self._q
        if -1.0 < w < 1.0:
            ang = math.acos(w) * 2.0
            s = math.sin(ang / 2.0)
            ln = self._eje.Length
            if ln < _EPS:
                ln = 1.0
            self._eje = Vector(x * ln / s, y * ln / s, z * ln / s)
            self._ang = ang
        else:
            self._eje = Vector(0.0, 0.0, 1.0)
            self._ang = 0.0

    def _eje_angulo(self, eje, ang):        # setValue(axis, angle)
        self._ang = ang
        red = ang - math.floor(ang / (2.0 * math.pi)) * (2.0 * math.pi)
        w = math.cos(red / 2.0)
        norm = Vector(eje)
        ln = norm.Length
        if ln != 0.0 and ln != 1.0:
            norm = Vector(norm.x / ln, norm.y / ln, norm.z / ln)
        if norm.Length > 0.5:
            self._eje = Vector(eje)
        else:                               # eje nulo: se conserva el anterior
            norm = Vector(self._eje)
            ln = norm.Length
            if ln != 0.0 and ln != 1.0:
                norm = Vector(norm.x / ln, norm.y / ln, norm.z / ln)
        s = math.sin(red / 2.0)
        self._q = [norm.x * s, norm.y * s, norm.z * s, w]

    def _desde_matriz(self, mat):           # setValue(Matrix4D)
        m = [mat._m[4 * i:4 * i + 4] for i in range(4)]
        q = [0.0, 0.0, 0.0, 0.0]
        tr = m[0][0] + m[1][1] + m[2][2]
        if tr > 0.0:
            s = math.sqrt(1.0 + tr)
            q[3] = 0.5 * s
            s = 0.5 / s
            q[0] = (m[2][1] - m[1][2]) * s
            q[1] = (m[0][2] - m[2][0]) * s
            q[2] = (m[1][0] - m[0][1]) * s
        else:
            i = 0
            if m[1][1] > m[0][0]: i = 1
            if m[2][2] > m[i][i]: i = 2
            j = (i + 1) % 3
            k = (i + 2) % 3
            s = math.sqrt((m[i][i] - (m[j][j] + m[k][k])) + 1.0)
            q[i] = s * 0.5
            s = 0.5 / s
            q[3] = (m[k][j] - m[j][k]) * s
            q[j] = (m[j][i] + m[i][j]) * s
            q[k] = (m[k][i] + m[i][k]) * s
        self._q = q
        self._evaluar()

    def _desde_vectores(self, desde, hacia):  # setValue(rotateFrom, rotateTo)
        u = Vector(desde)
        if u.Length > 0.0: u.normalize()
        v = Vector(hacia)
        if v.Length > 0.0: v.normalize()
        d = u.dot(v)
        w = u.cross(v)
        if w.Length == 0.0:
            if d > 0.0:
                self._fijar(0.0, 0.0, 0.0, 1.0)
            else:
                t = u.cross(Vector(1.0, 0.0, 0.0))
                if t.Length < _EPS:
                    t = u.cross(Vector(0.0, 1.0, 0.0))
                self._fijar(t.x, t.y, t.z, 0.0)
        else:
            self._eje_angulo(w, math.acos(max(-1.0, min(1.0, d))))

    # --- propiedades
    @property
    def Q(self):
        return tuple(self._q)

    @Q.setter
    def Q(self, q):
        self._fijar(*[_num(v) for v in q])

    @property
    def Axis(self):
        e = Vector(self._eje)
        ln = e.Length
        if ln != 0.0 and ln != 1.0:
            e = Vector(e.x / ln, e.y / ln, e.z / ln)
        return e

    @Axis.setter
    def Axis(self, eje):
        self._eje_angulo(eje, self._ang)

    @property
    def RawAxis(self):
        return Vector(self._eje)

    @property
    def Angle(self):
        return self._ang

    @Angle.setter
    def Angle(self, ang):
        self._eje_angulo(self._eje, _num(ang))

    # --- representación y comparación
    def __repr__(self):
        return "Rotation (%r, %r, %r, %r)" % tuple(self._q)
    __str__ = __repr__

    def __reduce__(self):
        return (Rotation, tuple(self._q))

    def __copy__(self):
        return self._clonar()

    def __deepcopy__(self, memo):
        return self._clonar()

    def __eq__(self, o):
        if not isinstance(o, Rotation):
            return NotImplemented
        a, b = self._q, o._q
        return a == b or all(x == -y for x, y in zip(a, b))

    def __ne__(self, o):
        r = self.__eq__(o)
        return r if r is NotImplemented else not r

    # --- operaciones
    def multiply(self, o):                  # operator*: copia de self y multRight(o)
        x0, y0, z0, w0 = self._q
        x1, y1, z1, w1 = o._q
        r = self._clonar()
        r._fijar(w0 * x1 + x0 * w1 + y0 * z1 - z0 * y1,
                 w0 * y1 - x0 * z1 + y0 * w1 + z0 * x1,
                 w0 * z1 + x0 * y1 - y0 * x1 + z0 * w1,
                 w0 * w1 - x0 * x1 - y0 * y1 - z0 * z1)
        return r

    def __mul__(self, o):
        if isinstance(o, Rotation):
            return self.multiply(o)
        if isinstance(o, Vector):
            return self.multVec(o)
        return NotImplemented

    def multVec(self, v):
        x, y, z, w = self._q
        x2, y2, z2, w2 = x * x, y * y, z * z, w * w
        sx, sy, sz = v.x, v.y, v.z
        return Vector((w2 + x2 - y2 - z2) * sx + 2.0 * (x * y - z * w) * sy + 2.0 * (x * z + y * w) * sz,
                      2.0 * (x * y + z * w) * sx + (w2 - x2 + y2 - z2) * sy + 2.0 * (y * z - x * w) * sz,
                      2.0 * (x * z - y * w) * sx + 2.0 * (x * w + y * z) * sy + (w2 - x2 - y2 + z2) * sz)

    def invert(self):
        self._q = [-self._q[0], -self._q[1], -self._q[2], self._q[3]]
        self._eje = -self._eje

    def inverted(self):
        r = self._clonar()
        r.invert()
        return r

    def isIdentity(self, tol=0.0):
        x, y, z, w = self._q
        if tol == 0.0:
            return (x == 0.0 and y == 0.0 and z == 0.0) and (w == 1.0 or w == -1.0)
        return Rotation().isSame(self, tol)

    def isNull(self):
        return all(v == 0.0 for v in self._q)

    def isSame(self, o, tol=0.0):
        if tol == 0.0:
            return self == o
        d = sum(a * b for a, b in zip(self._q, o._q))
        return math.fabs(d) >= 1.0 - tol / 2.0

    def toMatrix(self):
        x, y, z, w = self._q
        ln = math.sqrt(x * x + y * y + z * z + w * w)
        if ln > 0.0:
            x, y, z, w = x / ln, y / ln, z / ln, w / ln
        return Matrix(1.0 - 2.0 * (y * y + z * z), 2.0 * (x * y - z * w), 2.0 * (x * z + y * w), 0.0,
                      2.0 * (x * y + z * w), 1.0 - 2.0 * (x * x + z * z), 2.0 * (y * z - x * w), 0.0,
                      2.0 * (x * z - y * w), 2.0 * (y * z + x * w), 1.0 - 2.0 * (x * x + y * y), 0.0,
                      0.0, 0.0, 0.0, 1.0)

    def getYawPitchRoll(self):
        q = self._q
        q00, q11, q22, q33 = q[0] * q[0], q[1] * q[1], q[2] * q[2], q[3] * q[3]
        q01, q02, q03 = q[0] * q[1], q[0] * q[2], q[0] * q[3]
        q12, q13, q23 = q[1] * q[2], q[1] * q[3], q[2] * q[3]
        qd2 = 2.0 * (q13 - q02)
        if math.fabs(qd2 - 1.0) <= _EPS:
            y, p, r = 0.0, math.pi / 2.0, 2.0 * math.atan2(q[0], q[3])
        elif math.fabs(qd2 + 1.0) <= _EPS:
            y, p, r = 0.0, -math.pi / 2.0, 2.0 * math.atan2(q[0], q[3])
        else:
            y = math.atan2(2.0 * (q01 + q23), (q00 + q33) - (q11 + q22))
            p = math.pi / 2.0 if qd2 > 1.0 else (-math.pi / 2.0 if qd2 < -1.0 else math.asin(qd2))
            r = math.atan2(2.0 * (q12 + q03), (q22 + q33) - (q00 + q11))
        return ((y / math.pi) * 180.0, (p / math.pi) * 180.0, (r / math.pi) * 180.0)

    toEuler = getYawPitchRoll

    def setYawPitchRoll(self, y, p, r):
        y = (_num(y) / 180.0) * math.pi
        p = (_num(p) / 180.0) * math.pi
        r = (_num(r) / 180.0) * math.pi
        c1, s1 = math.cos(y / 2.0), math.sin(y / 2.0)
        c2, s2 = math.cos(p / 2.0), math.sin(p / 2.0)
        c3, s3 = math.cos(r / 2.0), math.sin(r / 2.0)
        self._fijar(c1 * c2 * s3 - s1 * s2 * c3,
                    c1 * s2 * c3 + s1 * c2 * s3,
                    s1 * c2 * c3 - c1 * s2 * s3,
                    c1 * c2 * c3 + s1 * s2 * s3)


# ------------------------------------------------------------------------------ Placement
class Placement(object):
    """Base.Placement: posición (Base) + rotación (Rotation)."""
    __slots__ = ('_base', '_rot')
    __hash__ = None

    def __init__(self, *args):
        n = len(args)
        self._base = Vector()
        self._rot = Rotation()
        if n == 0:
            return
        if n == 1 and isinstance(args[0], Placement):
            self._base = Vector(args[0]._base)
            self._rot = args[0]._rot._clonar()
        elif n == 1 and isinstance(args[0], Matrix):
            self.Matrix = args[0]
        elif n == 2 and isinstance(args[0], Vector) and isinstance(args[1], Rotation):
            self._base = Vector(args[0])
            self._rot = args[1]._clonar()
        elif n == 3 and isinstance(args[0], Vector) and isinstance(args[1], Rotation) and isinstance(args[2], Vector):
            # Placement(Base, Rotation, Center): gira alrededor de 'Center'
            base, rot, cen = args
            self._rot = rot._clonar()
            self._base = base + cen - rot.multVec(cen)
        elif n == 3 and isinstance(args[0], Vector) and isinstance(args[1], Vector):
            self._base = Vector(args[0])
            self._rot = Rotation(args[1], args[2])
        else:
            raise TypeError("Placement constructor accepts: (), (Placement), (Matrix), (Vector, Rotation), "
                            "(Vector, Rotation, Vector), (Vector, Vector, float)")

    @property
    def Base(self):
        return Vector(self._base)

    @Base.setter
    def Base(self, v):
        self._base = Vector(v)

    @property
    def Rotation(self):
        return self._rot._clonar()

    @Rotation.setter
    def Rotation(self, r):
        self._rot = r._clonar()

    @property
    def Matrix(self):
        return self.toMatrix()

    @Matrix.setter
    def Matrix(self, m):
        self._rot = Rotation(m)
        self._base = Vector(m._m[3], m._m[7], m._m[11])

    def toMatrix(self):
        m = self._rot.toMatrix()
        m._m[3], m._m[7], m._m[11] = self._base.x, self._base.y, self._base.z
        return m

    def __repr__(self):
        y, p, r = self._rot.getYawPitchRoll()
        b = self._base
        return "Placement [Pos=(%s,%s,%s), Yaw-Pitch-Roll=(%s,%s,%s)]" % (
            _g(b.x), _g(b.y), _g(b.z), _g(y), _g(p), _g(r))
    __str__ = __repr__

    def __reduce__(self):
        return (Placement, (self._base, self._rot))

    def __copy__(self):
        p = Placement()
        p._base = Vector(self._base)
        p._rot = self._rot._clonar()
        return p

    def __deepcopy__(self, memo):
        return self.__copy__()

    def __eq__(self, o):
        if not isinstance(o, Placement):
            return NotImplemented
        return self._base == o._base and self._rot == o._rot

    def __ne__(self, o):
        r = self.__eq__(o)
        return r if r is NotImplemented else not r

    def copy(self):
        return Placement(self)

    def multVec(self, v):
        return self._rot.multVec(v) + self._base

    def multiply(self, o):
        return Placement(self._base + self._rot.multVec(o._base), self._rot.multiply(o._rot))

    def __mul__(self, o):
        if isinstance(o, Placement):
            return self.multiply(o)
        if isinstance(o, Vector):
            return self.multVec(o)
        return NotImplemented

    def inverse(self):
        ri = self._rot.inverted()
        return Placement(-ri.multVec(self._base), ri)

    def invert(self):
        p = self.inverse()
        self._base, self._rot = p._base, p._rot

    def move(self, v):
        self._base = self._base + v

    def isIdentity(self, tol=0.0):
        if tol == 0.0:
            return self._base.x == 0.0 and self._base.y == 0.0 and self._base.z == 0.0 and self._rot.isIdentity()
        return self._base.Length <= tol and self._rot.isIdentity(tol)


# ------------------------------------------------------------------------------- BoundBox
class BoundBox(object):
    """Base.BoundBox (caja alineada con los ejes)."""
    __slots__ = ('XMin', 'YMin', 'ZMin', 'XMax', 'YMax', 'ZMax')

    def __init__(self, *args):
        if len(args) == 0:
            self.XMin = self.YMin = self.ZMin = _DMAX
            self.XMax = self.YMax = self.ZMax = -_DMAX
        elif len(args) == 1 and isinstance(args[0], BoundBox):
            b = args[0]
            self.XMin, self.YMin, self.ZMin, self.XMax, self.YMax, self.ZMax = (
                b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)
        elif len(args) == 2 and isinstance(args[0], Vector) and isinstance(args[1], Vector):
            a, b = args
            self.XMin, self.XMax = min(a.x, b.x), max(a.x, b.x)
            self.YMin, self.YMax = min(a.y, b.y), max(a.y, b.y)
            self.ZMin, self.ZMax = min(a.z, b.z), max(a.z, b.z)
        else:
            v = [_num(a) for a in args] + [0.0] * (6 - len(args))
            self.XMin, self.YMin, self.ZMin, self.XMax, self.YMax, self.ZMax = v[:6]

    def isValid(self):
        return self.XMin <= self.XMax and self.YMin <= self.YMax and self.ZMin <= self.ZMax

    def add(self, *args):
        if len(args) == 1 and isinstance(args[0], BoundBox):
            b = args[0]
            pts = [Vector(b.XMin, b.YMin, b.ZMin), Vector(b.XMax, b.YMax, b.ZMax)]
        elif len(args) == 1:
            pts = [args[0]]
        else:
            pts = [Vector(*args)]
        for p in pts:
            self.XMin = min(self.XMin, p.x); self.XMax = max(self.XMax, p.x)
            self.YMin = min(self.YMin, p.y); self.YMax = max(self.YMax, p.y)
            self.ZMin = min(self.ZMin, p.z); self.ZMax = max(self.ZMax, p.z)

    def isInside(self, p):
        return (self.XMin <= p.x <= self.XMax and self.YMin <= p.y <= self.YMax
                and self.ZMin <= p.z <= self.ZMax)

    @property
    def Center(self):
        return Vector((self.XMin + self.XMax) / 2.0, (self.YMin + self.YMax) / 2.0, (self.ZMin + self.ZMax) / 2.0)

    @property
    def XLength(self): return self.XMax - self.XMin
    @property
    def YLength(self): return self.YMax - self.YMin
    @property
    def ZLength(self): return self.ZMax - self.ZMin

    @property
    def DiagonalLength(self):
        return math.sqrt(self.XLength ** 2 + self.YLength ** 2 + self.ZLength ** 2)

    def __repr__(self):
        return "BoundBox (%s, %s, %s, %s, %s, %s)" % tuple(
            _g(v) for v in (self.XMin, self.YMin, self.ZMin, self.XMax, self.YMax, self.ZMax))
    __str__ = __repr__


# -------------------------------------------------------------------------------- Console
# Destino de los mensajes: None = se descartan (la app puede no tener consola).
# Para depurar: FreeCAD.destino_consola = lambda nivel, texto: print(nivel, texto, end='')
destino_consola = None


def _emitir(nivel, texto):
    d = destino_consola
    if d is not None:
        try:
            d(nivel, texto)
        except Exception:
            pass


class _Console(object):
    def PrintMessage(self, texto): _emitir('mensaje', texto)
    def PrintLog(self, texto): _emitir('log', texto)
    def PrintWarning(self, texto): _emitir('aviso', texto)
    def PrintError(self, texto): _emitir('error', texto)
    def PrintCritical(self, texto): _emitir('critico', texto)
    def PrintNotification(self, texto): _emitir('notificacion', texto)
    def PrintDeveloperWarning(self, texto): _emitir('aviso', texto)
    def PrintDeveloperError(self, texto): _emitir('error', texto)
    def PrintUserWarning(self, texto): _emitir('aviso', texto)
    def PrintUserError(self, texto): _emitir('error', texto)


Console = _Console()


# ------------------------------------------------------------------------------- ParamGet
class ParameterGrp(object):
    """Grupo de parámetros en memoria (sustituye a user.cfg de FreeCAD)."""

    def __init__(self, ruta):
        self._ruta = ruta
        self._valores = {}

    def _get(self, tipo, nombre, defecto):
        return self._valores.get((tipo, nombre), defecto)

    def _set(self, tipo, nombre, valor):
        self._valores[(tipo, nombre)] = valor

    def GetBool(self, nombre, defecto=False): return self._get('b', nombre, bool(defecto))
    def SetBool(self, nombre, valor): self._set('b', nombre, bool(valor))
    def GetInt(self, nombre, defecto=0): return self._get('i', nombre, int(defecto))
    def SetInt(self, nombre, valor): self._set('i', nombre, int(valor))
    def GetUnsigned(self, nombre, defecto=0): return self._get('u', nombre, int(defecto))
    def SetUnsigned(self, nombre, valor): self._set('u', nombre, int(valor))
    def GetFloat(self, nombre, defecto=0.0): return self._get('f', nombre, float(defecto))
    def SetFloat(self, nombre, valor): self._set('f', nombre, float(valor))
    def GetString(self, nombre, defecto=''): return self._get('s', nombre, str(defecto))
    def SetString(self, nombre, valor): self._set('s', nombre, str(valor))

    def RemBool(self, nombre): self._valores.pop(('b', nombre), None)
    def RemInt(self, nombre): self._valores.pop(('i', nombre), None)
    def RemFloat(self, nombre): self._valores.pop(('f', nombre), None)
    def RemString(self, nombre): self._valores.pop(('s', nombre), None)
    def RemUnsigned(self, nombre): self._valores.pop(('u', nombre), None)

    def GetGroup(self, nombre):
        return ParamGet(self._ruta + '/' + nombre)

    def GetGroupName(self):
        return self._ruta.rsplit('/', 1)[-1]

    def IsEmpty(self):
        return not self._valores

    def Clear(self):
        self._valores.clear()


_parametros = {}


def ParamGet(ruta):
    grp = _parametros.get(ruta)
    if grp is None:
        grp = _parametros[ruta] = ParameterGrp(ruta)
    return grp


_CONFIG = {
    'ExeName': 'FreeCAD',
    'ExeVendor': 'FreeCAD',
    'BuildVersionMajor': '1',
    'BuildVersionMinor': '1',
    'BuildVersionPoint': '3',
    'BuildRevision': '',
}


def ConfigGet(nombre):
    return _CONFIG.get(nombre, '')


def ConfigSet(nombre, valor):
    _CONFIG[nombre] = str(valor)


def Version():
    return [_CONFIG['BuildVersionMajor'], _CONFIG['BuildVersionMinor'], _CONFIG['BuildVersionPoint'],
            _CONFIG['BuildRevision']]


# Espacio de nombres FreeCAD.Base
Base = types.ModuleType('FreeCAD.Base', 'Shim de FreeCAD.Base')
for _n in ('Vector', 'Vector2d', 'Matrix', 'Rotation', 'Placement', 'BoundBox', 'Console',
           'ParamGet', 'FreeCADError'):
    setattr(Base, _n, globals()[_n])
del _n
