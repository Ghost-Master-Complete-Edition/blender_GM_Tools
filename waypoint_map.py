
# Created by Leo 7th December, 2026

import bpy
import mathutils
from mathutils import Vector
from collections import defaultdict

import gpu
from gpu_extras.batch import batch_for_shader

_waylinks_draw_handler = None
_waypoint_links = []

def wpmap_error(msg):
    print("Waypoint Map error: " + msg)

def draw_waylinks():


    if (_waylinks_draw_handler == None):
        return

    if (len(_waypoint_links) == 0):
       return 

    vertices = []
    colors = []

    for p0, p1, color in _waypoint_links:
        vertices.extend((p0, p1))
        colors.extend((color, color))
 
    shader = gpu.shader.from_builtin('SMOOTH_COLOR')

    batch = batch_for_shader(
        shader,
        'LINES',
        {
            "pos": vertices,
            "color": colors
        }
    )

    gpu.state.line_width_set(2.0)
    batch.draw(shader)
    gpu.state.line_width_set(1.0)


def do_waypoint_map_sanity_check():

    wmap = bpy.context.scene.objects.get("Waypoint Map")
    
    if (wmap == None):
        wpmap_error("No waypoint map")
        return
    
    wps = next((child for child in wmap.children if child.name == "Points"), None)

    # Go through all nodes and set display to cubes of 0.01m
    if (wps != None):
        for p in wps.children:
            if p.type == 'EMPTY':
                p.empty_display_type = 'CUBE'
                p.empty_display_size = 0.1
        
    wls = next((child for child in wmap.children if child.name == "Links"), None)


    if (wls != None):
        for l in wls.children:
            if l.type == 'EMPTY':

                l.empty_display_type = 'CUBE'
                l.empty_display_size = 0.0001

                p0_name = l.get("p0")
                p1_name = l.get("p1")

                if (p0_name == None or p1_name == None):
                    wpmap_error("Link " + l.name + " is broken! It has no nodes")
                    continue

                p0 = bpy.context.scene.objects.get(p0_name)
                p1 = bpy.context.scene.objects.get(p1_name)

                if (p0 == None or p1 == None):
                    if (p0 == None and p1 == None):
                        wpmap_error("Link " + l.name + " is broken! Its nodes can't be found: " + p0_name + " and " + p1_name)
                    elif (p0 == None):
                        wpmap_error("Link " + l.name + " is broken! Its node can't be found: " + p0_name)
                    else:
                        wpmap_error("Link " + l.name + " is broken! Its node can't be found: " + p1_name)

                    continue


def enable_draw_waylinks():
    global _waylinks_draw_handler

    if _waylinks_draw_handler is None:
        _waylinks_draw_handler = bpy.types.SpaceView3D.draw_handler_add(
            draw_waylinks,
            (),
            'WINDOW',
            'POST_VIEW'
        )

def disable_draw_waylinks():
    global _waylinks_draw_handler

    if _waylinks_draw_handler is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_waylinks_draw_handler, 'WINDOW')
        _waylinks_draw_handler = None


def update_waypoint_map_visibility(self, context):

    if self.draw_waypoint_map:
        enable_draw_waylinks()
        update_waylink_draw_vertices()
    else:
        disable_draw_waylinks()
        _waypoint_links.clear()


def find_child_obj(object, child_name):
        found = next((child for child in object.children if child.name == child_name), None)
        return found

def get_color_for_waylink(l):


    alpha = 0.7

    if (l.get("reserved_1") == True):
        return (0,1,0,alpha)
    if (l.get("reserved_2") == True):
            return (0,0,128/255.0,alpha)
    if (l.get("reserved_3") == True):
            return (1,1,0,alpha)
    if (l.get("reserved_4") == True):
            return (0,128/255.0,0,alpha)
    if (l.get("reserved_5") == True):
            return (0,128/255.0,128/255.0,alpha)
    if (l.get("reserved_6") == True):
            return (128/255.0,0,0,alpha)

    return (1,1,1,alpha)


def update_waylink_draw_vertices():

    _waypoint_links.clear()

    wmap = bpy.context.scene.objects.get("Waypoint Map")
    if (wmap):
        wps = find_child_obj(wmap, "Points")
        if (wps):
            wls = find_child_obj(wmap, "Links")
            if (wls):
                for l in wls.children:
                    if l.type == 'EMPTY':

                        p0_name = l.get("p0")
                        p1_name = l.get("p1")

                        if (p0_name == None or p1_name == None):
                            continue

                        p0 = bpy.context.scene.objects.get(p0_name)
                        p1 = bpy.context.scene.objects.get(p1_name)
        
                        if (p0 == None or p1 == None):
                            continue

                        start = p0.matrix_world.translation.copy()
                        end = p1.matrix_world.translation.copy()
                        c = get_color_for_waylink(l)
                        _waypoint_links.append((start, end, c))

                        # Add an arrow if one way link
                        if (l.get("one_way") == True):

                            dir = end - start
                            arrow_base = start+(dir*0.3)
                            dir = dir.normalized()
                            side = Vector.cross(dir, Vector((0,0,1))) * 0.2
                            arrowTip=arrow_base+dir*0.2

                            # Make a triangle
                            _waypoint_links.append((arrow_base - side, arrow_base + side, c))
                            _waypoint_links.append((arrow_base + side, arrowTip,c))
                            _waypoint_links.append((arrowTip, arrow_base - side, c))
                        

def waypoint_update_timer():
    if _waylinks_draw_handler:
        update_waylink_draw_vertices()
    return 1.0

class OBJECT_OT_WaypointMapUpdateEmpties(bpy.types.Operator):
    """Updates display type of empties of points and links"""
    bl_idname = "object.wmap_update_empties"
    bl_label = "Update Empties"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):

        wmap = bpy.context.scene.objects.get("Waypoint Map")
        if (wmap):
        
            wps = next((child for child in wmap.children if child.name == "Points"), None)

            # Go through all nodes and set display to cubes of 0.01m
            if (wps):
                for p in wps.children:
                    if p.type == 'EMPTY':
                        p.empty_display_type = 'CUBE'
                        p.empty_display_size = 0.1
                
            wls = next((child for child in wmap.children if child.name == "Links"), None)


            if (wls):
                for l in wls.children:
                    if l.type == 'EMPTY':
                        l.empty_display_type = 'CUBE'
                        l.empty_display_size = 0.0001

        return {'FINISHED'}
       
def register():
    bpy.utils.register_class(OBJECT_OT_WaypointMapUpdateEmpties)
    if not bpy.app.timers.is_registered(waypoint_update_timer):
        bpy.app.timers.register(waypoint_update_timer)
    
def unregister():
    bpy.utils.unregister_class(OBJECT_OT_WaypointMapUpdateEmpties)
    if bpy.app.timers.is_registered(waypoint_update_timer):
        bpy.app.timers.unregister(waypoint_update_timer)
    
    
if __name__ == "__main__":
    register()