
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

    gpu.state.depth_test_set('LESS_EQUAL')
    gpu.state.depth_mask_set(False)  # Don't write line depth into the depth buffer

    gpu.state.line_width_set(2.0)
    batch.draw(shader)
    gpu.state.line_width_set(1.0)

    gpu.state.depth_mask_set(True)
    gpu.state.depth_test_set('NONE')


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

                l.empty_display_type = 'PLAIN_AXES'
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
        update_empties()
        update_waylink_draw_vertices()
        enable_draw_waylinks()
    else:
        disable_draw_waylinks()
        _waypoint_links.clear()


def find_child_obj(object, child_name):
        found = next((child for child in object.children if child.name == child_name), None)
        return found

def find_or_create_child_obj(parent, child_name):
    found = next((child for child in parent.children if child.name == child_name), None)

    if found is not None:
        return found

    # Create an Empty
    obj = bpy.data.objects.new(child_name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent

    return obj

def get_color_for_waylink(l):


    alpha = 1.0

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


def update_waylink_mesh(l, pos0, pos1):
    mesh_name = l.name + "_Mesh"
    obj_name = l.name + "_Visual"

    # Find or create the child mesh object
    mesh_obj = bpy.data.objects.get(obj_name)

    if mesh_obj is None:
        mesh = bpy.data.meshes.new(mesh_name)
        mesh_obj = bpy.data.objects.new(obj_name, mesh)
        l.objects.link(mesh_obj) if False else None
        l_collection = l.users_collection[0]
        l_collection.objects.link(mesh_obj)
        mesh_obj.parent = l

    mesh = mesh_obj.data
    mesh.clear_geometry()
    mesh.from_pydata(
        [pos0, pos1],  # Vertices
        [(0, 1)],  # Edges
        []         # Faces
    )
    mesh.update()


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

                        #update_waylink_mesh(l, start, end)
                        # Position the waylink empty between the nodes
                        l.matrix_world.translation = (start + end) / 2.0

                       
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


def update_visualization_mesh_for_empty(e, size=0.1):

    if (len(e.children) == 0):


        vertices = [
            (-size, -size, -size),
            ( size, -size, -size),
            ( size,  size, -size),
            (-size,  size, -size),
            (-size, -size,  size),
            ( size, -size,  size),
            ( size,  size,  size),
            (-size,  size,  size),
        ]

        faces = [
            (0, 3, 2, 1),  # Bottom
            (4, 5, 6, 7),  # Top
            (0, 1, 5, 4),  # Front
            (2, 3, 7, 6),  # Back
            (0, 4, 7, 3),  # Left
            (1, 2, 6, 5),  # Right
        ]

        mesh = bpy.data.meshes.new(e.name + "_visual")
        mesh.from_pydata(vertices, [], faces)
        mesh.update()

        obj = bpy.data.objects.new(e.name + "_visual", mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent = e
        obj.hide_select = True
        

def update_empties():
    wmap = bpy.context.scene.objects.get("Waypoint Map")
    if (wmap):
    
        wps = next((child for child in wmap.children if child.name == "Points"), None)

        # Go through all nodes and set display to cubes of 0.01m
        if (wps):
            for p in wps.children:
                if p.type == 'EMPTY':
                    p.empty_display_type = 'CUBE'
                    p.empty_display_size = 0.1
                    update_visualization_mesh_for_empty(p, 0.1)
            
        wls = next((child for child in wmap.children if child.name == "Links"), None)


        if (wls):
            for l in wls.children:
                if l.type == 'EMPTY':
                    l.empty_display_type = 'SPHERE'
                    l.empty_display_size = 0.1

class OBJECT_OT_WaypointMapUpdateEmpties(bpy.types.Operator):
    """Updates display type of empties of points and links"""
    bl_idname = "object.wmap_update_empties"
    bl_label = "Update Empties"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        update_empties() 
        return {'FINISHED'}
  

class OBJECT_OT_WaypointMapLinkSelectedNodes(bpy.types.Operator):
    """Updates display type of empties of points and links"""
    bl_idname = "object.wmap_link_selected_nodes"
    bl_label = "Link Selected"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):


        wmap = bpy.context.scene.objects.get("Waypoint Map")
        if (wmap == None):
            wpmap_error("No waypoint map")
            return {'CANCELLED'}

        wls = find_or_create_child_obj(wmap, "Links")

        if (len(context.selected_objects) != 2):
            wpmap_error("Must select 2 waypoint nodes!")
            return {'CANCELLED'}

        

        # Make sure they are waypoint nodes
        p0 = context.selected_objects[0]
        if (p0.parent == None or p0.parent.parent != wmap):
            wpmap_error("Selected object is not a waypoint node!")
            return {'CANCELLED'}
        
        p1 = context.selected_objects[1]
        if (p1.parent == None or p1.parent.parent != wmap):
            wpmap_error("Selected object is not a waypoint node!")
            return {'CANCELLED'}


        l = bpy.data.objects.new("link", None)
        bpy.context.collection.objects.link(l)
        l.parent = wls
        
        l["p0"] = p0.name
        l["p1"] = p1.name

        update_empties()
        update_waylink_draw_vertices()

        return {'FINISHED'}

class OBJECT_OT_WaypointMapCreateConnectedNode(bpy.types.Operator):
    bl_idname = "object.wmap_create_node"
    bl_label = "Create Connected Node"
    bl_options = {'REGISTER'}

    def execute(self, context):

        wmap = bpy.context.scene.objects.get("Waypoint Map")
        wps = None
        if (wmap):
            wps = next((child for child in wmap.children if child.name == "Points"), None)
        if (wps == None):
            return {'CANCELLED'}

        wls = next((child for child in wmap.children if child.name == "Links"), None)
        if (wls == None):
            return {'CANCELLED'}

        new_objs = []
        for obj in context.selected_objects:
            if (obj.parent == wps):
                new_obj = obj.copy()
                bpy.context.collection.objects.link(new_obj)
                new_obj.parent = wps

                new_objs.append(new_obj)

                # Also new waylink
                new_link = bpy.data.objects.new("link", None)
                bpy.context.collection.objects.link(new_link)
                new_link.parent = wls

                new_link["p0"] = obj.name
                new_link["p1"] = new_obj.name


        for obj in context.selected_objects:
            obj.select_set(False)

        for new_obj in new_objs:
            new_obj.select_set(True)
        
        update_empties()
        update_waylink_draw_vertices()

        return {'FINISHED'}


def find_link_for_nodes(p0, p1):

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

                        if (p0.name == p0_name or p0.name == p1_name):
                            if (p1.name == p0_name or p1.name == p1_name):
                                return l

    return None

def get_selected_links(context):
    wmap = bpy.context.scene.objects.get("Waypoint Map")
    if (wmap == None):
        wpmap_error("No waypoint map")
        return {'CANCELLED'}

    wls = find_child_obj(wmap, "Links")
    # Is it a link selected or is it two nodes

    # l = None

    # if (len(context.selected_objects) == 1):
    #     l = context.selected_objects[0]
    #     if (l.parent != wls):
    #         wpmap_error("Must select either 2 nodes or a link")
    #         return None
        
    # elif (len(context.selected_objects) == 2):
    #     p0 = context.selected_objects[0]
    #     if (p0.parent == None or p0.parent.parent != wmap):
    #         wpmap_error("Selected object is not a waypoint node!")
    #         return None
                
    #     p1 = context.selected_objects[1]
    #     if (p1.parent == None or p1.parent.parent != wmap):
    #         wpmap_error("Selected object is not a waypoint node!")
    #         return None

    #     l = find_link_for_nodes(p0, p1)
    #     if (l == None):
    #         wpmap_error("These nodes aren't linked")
    #         return None

    # Filter out non links from selected objs
    ret = []
    for maybe_l in context.selected_objects:
        if (maybe_l.parent == wls):
            ret.append(maybe_l)

    return ret

class OBJECT_OT_WaypointMapUnlink(bpy.types.Operator):
    """Removes a link"""
    bl_idname = "object.wmap_unlink"
    bl_label = "Unlink"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        ls = get_selected_links(context)
        if (len(ls) == 0):
            return {'CANCELLED'}

        for l in ls:
            bpy.data.objects.remove(l, do_unlink=True)
        update_empties()
        update_waylink_draw_vertices()

        return {'FINISHED'}

class OBJECT_OT_WaypointMapSubdivide(bpy.types.Operator):
    """Add middle points to link"""
    bl_idname = "object.wmap_subdiv"
    bl_label = "Subdivide"
    bl_options = {'REGISTER'}

    num_subdivs: bpy.props.IntProperty(
        name="Num Subdivs",
        description="Number of new waypoints to create",
        default=4,
        min=1
    )

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):


        if self.num_subdivs <= 0:
            return {'CANCELLED'}

        ls = get_selected_links(context)
        if (len(ls) == 0):
            return {'CANCELLED'}

        

        wmap = bpy.context.scene.objects.get("Waypoint Map")
        wps = None
        if (wmap):
            wps = next((child for child in wmap.children if child.name == "Points"), None)
        if (wps == None):
            return {'CANCELLED'}

        wls = next((child for child in wmap.children if child.name == "Links"), None)
        if (wls == None):
            return {'CANCELLED'}
        

        for l in ls:

            one_way = l.get("one_way") == True
            r1 = l.get("reserved_1") == True
            r2 = l.get("reserved_2") == True
            r3 = l.get("reserved_3") == True
            r4 = l.get("reserved_4") == True
            r5 = l.get("reserved_5") == True
            r6 = l.get("reserved_6") == True

            p0 = bpy.context.scene.objects.get(l["p0"])
            p1 = bpy.context.scene.objects.get(l["p1"])

            if (p0.parent == wps and p1.parent == wps):


                # Unlink
                bpy.data.objects.remove(l, do_unlink=True)

                dir = p1.matrix_world.translation - p0.matrix_world.translation
                subdivs = self.num_subdivs+1

                increment = dir/subdivs
                pos = p0.matrix_world.translation.copy()

                pold = p0

                for i in range(subdivs):
                    pos += increment
                    # Create node here

                    new_node = None
                    if (i+1 == subdivs):
                        new_node = p1
                    else:
                        new_node = bpy.data.objects.new("wp", None)
                        bpy.context.collection.objects.link(new_node)
                        new_node.parent = wps
                        new_node.matrix_world.translation = pos.copy()


                    # Create link with node
                    new_link = bpy.data.objects.new("link", None)
                    bpy.context.collection.objects.link(new_link)
                    new_link.parent = wls

                    if one_way: new_link["one_way"] = True
                    if r1: new_link["reserved_1"] = True
                    if r2: new_link["reserved_2"] = True
                    if r3: new_link["reserved_3"] = True
                    if r4: new_link["reserved_4"] = True
                    if r5: new_link["reserved_5"] = True
                    if r6: new_link["reserved_6"] = True

                    new_link["p0"] = pold.name
                    new_link["p1"] = new_node.name

                    pold = new_node
                    

        update_empties()
        update_waylink_draw_vertices()

        return {'FINISHED'}

class OBJECT_OT_WaypointMapToggleOneWay(bpy.types.Operator):
    bl_idname = "object.wmap_toggle_one_way"
    bl_label = "Toggle One Way"
    bl_options = {'REGISTER'}

    def execute(self, context):
        ls = get_selected_links(context)
        if (len(ls) == 0):
            return {'CANCELLED'}

        for l in ls:
            if (l.get("one_way") == False or l.get("one_way") == None):
                l["one_way"] = True
            else:
                l["one_way"] = False
        
        update_waylink_draw_vertices()

        return {'FINISHED'}

class OBJECT_OT_WaypointMapToggleDir(bpy.types.Operator):
    bl_idname = "object.wmap_toggle_dir"
    bl_label = "Toggle Dir"
    bl_options = {'REGISTER'}

    def execute(self, context):
        ls = get_selected_links(context)
        if (len(ls) == 0):
            return {'CANCELLED'}

        for l in ls:
            n = l["p0"]
            l["p0"] = l["p1"]
            l["p1"] = n

        update_waylink_draw_vertices()

        return {'FINISHED'}

class OBJECT_OT_WaypointMapToggleReserved(bpy.types.Operator):
    bl_idname = "object.wmap_toggle_reserved"
    bl_label = "Toggle Reserved"
    bl_options = {'REGISTER', 'UNDO'}

    reserved_idx: bpy.props.IntProperty(
        name="Reserved Index",
        default=0,
        min=0,
        max=5
    )

    def execute(self, context):
        ls = get_selected_links(context)
        if (len(ls) == 0):
            return {'CANCELLED'}

        prop = ""
        match self.reserved_idx:
            case 0: prop = "reserved_1"
            case 1: prop = "reserved_2"
            case 2: prop = "reserved_3"
            case 3: prop = "reserved_4"
            case 4: prop = "reserved_5"
            case 5: prop = "reserved_6"
            case _:
                wpmap_error("Unknown reserved index")
                return {'CANCELLED'}
           
        for l in ls:
            if (l.get(prop) == False or l.get(prop) == None):
                l[prop] = True
            else:
                l[prop] = False
        update_waylink_draw_vertices()

        return {'FINISHED'}
    
       
def register():
    bpy.utils.register_class(OBJECT_OT_WaypointMapUpdateEmpties)
    bpy.utils.register_class(OBJECT_OT_WaypointMapLinkSelectedNodes)
    bpy.utils.register_class(OBJECT_OT_WaypointMapUnlink)
    bpy.utils.register_class(OBJECT_OT_WaypointMapCreateConnectedNode)
    bpy.utils.register_class(OBJECT_OT_WaypointMapSubdivide)
    bpy.utils.register_class(OBJECT_OT_WaypointMapToggleOneWay)
    bpy.utils.register_class(OBJECT_OT_WaypointMapToggleDir)
    bpy.utils.register_class(OBJECT_OT_WaypointMapToggleReserved)
    if not bpy.app.timers.is_registered(waypoint_update_timer):
        bpy.app.timers.register(waypoint_update_timer)
    
def unregister():
    bpy.utils.unregister_class(OBJECT_OT_WaypointMapUpdateEmpties)
    bpy.utils.unregister_class(OBJECT_OT_WaypointMapLinkSelectedNodes)
    bpy.utils.unregister_class(OBJECT_OT_WaypointMapUnlink)
    bpy.utils.unregister_class(OBJECT_OT_WaypointMapCreateConnectedNode)
    bpy.utils.unregister_class(OBJECT_OT_WaypointMapSubdivide)
    bpy.utils.unregister_class(OBJECT_OT_WaypointMapToggleOneWay)
    bpy.utils.unregister_class(OBJECT_OT_WaypointMapToggleDir)
    bpy.utils.unregister_class(OBJECT_OT_WaypointMapToggleReserved)
    if bpy.app.timers.is_registered(waypoint_update_timer):
        bpy.app.timers.unregister(waypoint_update_timer)
    
    
if __name__ == "__main__":
    register()