"""Build-time source edits for ManimGL 1.7.2, guarded against upstream drift."""
def adjust(key,data):
    if not key.startswith('modules/manimlib/'):return data
    text=data.decode('utf8')
    def swap(before,after):
        nonlocal text
        if text.count(before)!=1:raise ValueError((key,before))
        text=text.replace(before,after)
    if key.endswith(('/camera/camera_frame.py','/utils/space_ops.py')):
        swap('from scipy.spatial.transform import Rotation',
             'from mgl_boot import LazyRotation as Rotation')
    if key.endswith('/utils/space_ops.py'):
        swap('    return Rotation.from_rotvec(angle * normalize(axis)).as_matrix()', '''    # SVGMobject flips every parsed glyph about +X. Keep sin(pi)'s
    # residual, matching the double-precision quaternion matrix.
    if angle == np.pi and np.array_equal(axis, [1,0,0]):
        s = math.sin(math.pi)
        return np.array([[1.,0.,0.],[0.,-1.,-s],[0.,s,-1.]])
    return Rotation.from_rotvec(angle * normalize(axis)).as_matrix()'''.replace('math.sin(math.pi)','np.sin(np.pi)'))
    if key.endswith('/camera/camera_frame.py'):
        swap('Rotation.identity().as_quat()','np.array([0.,0.,0.,1.])')
        swap('self.default_orientation = Rotation.identity()','self._default_orientation = None')
        swap('self.default_orientation = self.get_orientation()', '''self._default_orientation = (
            None if np.array_equal(self.uniforms["orientation"],[0,0,0,1])
            else self.get_orientation()
        )''')
        swap('            rot = Rotation.identity()', '''            self.uniforms["orientation"][:] = [0.,0.,0.,1.]
            return self''')
        swap('    def make_orientation_default(self):','''    @property
    def default_orientation(self):
        if self._default_orientation is None:
            self._default_orientation = Rotation.identity()
        return self._default_orientation

    @default_orientation.setter
    def default_orientation(self, value):
        self._default_orientation = value

    def make_orientation_default(self):''')
        swap('return self.get_orientation().as_matrix().T',
             '''q = self.uniforms["orientation"]
        if q[3] == 1 and q[0] == q[1] == q[2] == 0:
            return np.eye(3)
        return self.get_orientation().as_matrix().T''')
        swap('orientation = self.get_orientation()\n        if np.isclose',
             '''if np.array_equal(self.uniforms["orientation"], [0,0,0,1]):
            return np.zeros(3)
        orientation = self.get_orientation()
        if np.isclose''')
    if key.endswith('/mobject/vector_field.py'):
        swap('from scipy.integrate import solve_ivp','''def solve_ivp(*args, **kwargs):
    from scipy.integrate import solve_ivp as solve
    return solve(*args, **kwargs)''')
    if key.endswith('/utils/bezier.py'):
        swap('from scipy import linalg','')
        swap('return linalg.solve_banded','from scipy import linalg\n        return linalg.solve_banded')
        swap('return linalg.solve(matrix','from scipy import linalg\n            return linalg.solve(matrix')
    if key.endswith('/mobject/svg/string_mobject.py'):
        swap('from scipy.optimize import linear_sum_assignment','')
        swap('from scipy.spatial.distance import cdist','')
        swap('        distance_matrix = cdist(','''        from scipy.optimize import linear_sum_assignment
        from scipy.spatial.distance import cdist
        distance_matrix = cdist(''')
    if key.endswith('/mobject/svg/tex_mobject.py'):
        swap('        return latex_to_svg(content,',r'''        if (self.tex_environment == "align*" and not self.additional_preamble
                and not self.template and self.use_labelled_svg and len(self.labelled_spans)==1
                and self.alignment == r"\centering"):
            from mgl_boot import math_svg
            svg = math_svg(self.tex_string)
            if svg is not None:
                return svg
        return latex_to_svg(content,''')
    return text.encode('utf8')
