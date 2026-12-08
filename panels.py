import bpy
from .map_editing import update_ice_layer_visibility
from .map_editing import update_invisible_flag_visibility
from .map_editing import update_floor_visibility
from .map_editing import update_collider_visibility

from .waypoint_map import update_waypoint_map_visibility

class GHOST_MASTER_HELPER_PT_GeneralPanel(bpy.types.Panel):
    # Creates the main panel
    bl_label = "Ghost Master Tools General"
    bl_idname = "GHOST_MASTER_TOOLS_PT_general_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "GM Tools"

    # Define properties
    bpy.types.Scene.use_render_flags = bpy.props.BoolProperty(name="Render Flags", default=False)
    bpy.types.Scene.use_armature_flags = bpy.props.BoolProperty(name="Armature", default=False)

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        # Button to Set Specular Tint to Black
        layout.operator("object.set_specular_tint_to_black", text="Set Specular Tint to Black")

        # Button to Setup Alpha Clip Material
        layout.operator("object.setup_alpha_clip_material", text="Setup Alpha Clip Material")


        # Armature Panel
        row = layout.row()
        row.prop(scene, "use_armature_flags", text="Armature", icon="TRIA_DOWN" if scene.use_armature_flags else "TRIA_RIGHT", emboss=False)
        if scene.use_armature_flags:
            col = layout.column(align=True)
            col.operator("armature.set_headbone", text="Set Headbone")
            col.operator("armature.set_chainpoint", text="Set Chainpoint")
            col.operator("armature.set_spellpoint", text="Set SpellPoint")

class GHOST_MASTER_HELPER_PT_MapEditingPanel(bpy.types.Panel):
    # Creates the map editing panel
    bl_label = "Map Editing"
    bl_idname = "GHOST_MASTER_HELPER_PT_map_editing_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "GM Tools"

    # Define properties
    bpy.types.Scene.use_map_editing = bpy.props.BoolProperty(name="Map Editing", default=False)
    bpy.types.Scene.use_floor_view = bpy.props.BoolProperty(name="Current Floor View", default=False)

    bpy.types.Scene.show_ice_layer = bpy.props.BoolProperty(name="Show Ice Layer", default=True, update=update_ice_layer_visibility)
    bpy.types.Scene.show_invisible_flag = bpy.props.BoolProperty(name="Show Invisible Flag", default=False, update=update_invisible_flag_visibility)
    bpy.types.Scene.show_collider_objects = bpy.props.BoolProperty(name="Show Colliders", default=False, update=update_collider_visibility)


    bpy.types.Scene.show_floor_1 = bpy.props.BoolProperty(name="Floor 1", default=True, update=update_floor_visibility)
    bpy.types.Scene.show_floor_2 = bpy.props.BoolProperty(name="Floor 2", default=True, update=update_floor_visibility)
    bpy.types.Scene.show_floor_3 = bpy.props.BoolProperty(name="Floor 3", default=True, update=update_floor_visibility)
    bpy.types.Scene.show_floor_4 = bpy.props.BoolProperty(name="Floor 4", default=True, update=update_floor_visibility)
    bpy.types.Scene.show_floor_5 = bpy.props.BoolProperty(name="Floor 5", default=True, update=update_floor_visibility)
    bpy.types.Scene.show_floor_6 = bpy.props.BoolProperty(name="Floor 6", default=True, update=update_floor_visibility)

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        # Map Editing Panel
        col = layout.column(align=True)
        col.prop(scene, "show_ice_layer", text="Show Ice Layer", toggle=True)
        col.prop(scene, "show_invisible_flag", text="Show Invisible Flag", toggle=True)
        col.prop(scene, "show_collider_objects", text="Show Colliders", toggle=True)

        # Add a separator (space) between "Show Invisible Flag" and "Current Floor View"
        layout.separator()

        # Current Floor View Panel
        row = layout.row()
        row.prop(scene, "use_floor_view", text="Current Floor View", icon="TRIA_DOWN" if scene.use_floor_view else "TRIA_RIGHT", emboss=False)
        if scene.use_floor_view:
            col = layout.column(align=True)
            col.prop(scene, "show_floor_6", text="Floor 6", toggle=True)
            col.prop(scene, "show_floor_5", text="Floor 5", toggle=True)
            col.prop(scene, "show_floor_4", text="Floor 4", toggle=True)
            col.prop(scene, "show_floor_3", text="Floor 3", toggle=True)
            col.prop(scene, "show_floor_2", text="Floor 2", toggle=True)
            col.prop(scene, "show_floor_1", text="Floor 1", toggle=True)

        # Add a separator (space) before the "Set Floor" button
        layout.separator()
        
        # Set Floor Button
        layout.operator("object.set_floor_property", text="Set Floor")
        layout.operator("object.split_faces_keep_normals", text="Split Faces Normal Transfer")

class GHOST_MASTER_HELPER_PT_GhostMasterAnimationPanel(bpy.types.Panel):
    """Creates IK setup for Ghost Master rig"""
    bl_label = "Ghost Master Animation"
    bl_idname = "OBJECT_PT_ghost_master_anim"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'GM Tools'

    # Define properties
    bpy.types.Scene.use_FK_IK_Switch = bpy.props.BoolProperty(name="FK/IK Switch", default=True)

    def draw(self, context):
        layout = self.layout
        layout.operator("object.ghost_master_ik", text="Rig Setup")
        scene = context.scene
        row = layout.row()
        
        # Add button for FKIK switch
        row.prop(scene, "use_FK_IK_Switch", text="FK/IK Switch", icon="TRIA_DOWN" if scene.use_FK_IK_Switch else "TRIA_RIGHT", emboss=False)
        if scene.use_FK_IK_Switch:
            grid = layout.grid_flow(columns=2, even_columns=True, even_rows=True, align=True)
            grid.operator("object.switch_fkik_arm_r", text="Arm R")
            grid.operator("object.switch_fkik_leg_r", text="Leg R")
            grid.operator("object.switch_fkik_arm_l", text="Arm L")
            grid.operator("object.switch_fkik_leg_l", text="Leg L")

        # Add button for Delete rig Setup
        layout.operator("object.delete_rig_setup", text="Delete Rig Setup")

        #Add button for Sanity Check
        layout.operator("object.sanity_check", text="Sanity Check")


class GHOST_MASTER_HELPER_PT_EntityEditingPanel(bpy.types.Panel):
    # Creates the entity editing panel
    bl_label = "Entity Editing"
    bl_idname = "GHOST_MASTER_HELPER_PT_entity_editing_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "GM Tools"

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        #Add a button to transfer nullboxes
        layout.operator("object.transfer_nullboxes", text="Transfer Nullboxes")

        layout.separator()

        #Add a button to create UV driver
        layout.operator("object.create_uv_driver", text="Create UV Driver")

        #Add a button to relink UV Driver
        layout.operator("object.relink_uv_driver", text="Relink UV Driver")

class GHOST_MASTER_HELPER_PT_WaypointMapPanel(bpy.types.Panel):
    # Creates the waypoint map editing panel
    bl_label = "Waypoint Map Editing"
    bl_idname = "GHOST_MASTER_HELPER_PT_WaypointMapPanel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "GM Tools"

    bpy.types.Scene.draw_waypoint_map = bpy.props.BoolProperty(
        name="Draw Waypoint Map",
        default=False,
        update=update_waypoint_map_visibility
)

    def draw(self, context):

        layout = self.layout
        scene = context.scene
        layout.prop(context.scene, "draw_waypoint_map", text="Draw Waypoint Map", toggle=True)
        layout.separator()

        grid = layout.grid_flow(columns=2, even_columns=True, even_rows=True, align=True)
        grid.operator("object.wmap_link_selected_nodes", text="Link Selected")
        grid.operator("object.wmap_unlink", text="Unlink")
        grid.operator("object.wmap_subdiv", text="Subdivide")
        grid.operator("object.wmap_create_node", text="Duplicate Node")
        grid.operator("object.wmap_toggle_one_way", text="Toggle One Way")
        grid.operator("object.wmap_toggle_dir", text="Toggle Dir")
        layout.separator()

        layout.label(text="Toggle Reserved Flags")

        grid = layout.grid_flow(columns=3, even_columns=True, even_rows=True, align=True)

        for i in range(6):
            op = grid.operator("object.wmap_toggle_reserved", text=f"Reserved {i + 1}")
            op.reserved_idx = i



        

        
def register():
    bpy.utils.register_class(GHOST_MASTER_HELPER_PT_GeneralPanel)
    bpy.utils.register_class(GHOST_MASTER_HELPER_PT_MapEditingPanel)
    bpy.utils.register_class(GHOST_MASTER_HELPER_PT_GhostMasterAnimationPanel)
    bpy.utils.register_class(GHOST_MASTER_HELPER_PT_EntityEditingPanel)
    bpy.utils.register_class(GHOST_MASTER_HELPER_PT_WaypointMapPanel)

def unregister():
    bpy.utils.unregister_class(GHOST_MASTER_HELPER_PT_GeneralPanel)
    bpy.utils.unregister_class(GHOST_MASTER_HELPER_PT_MapEditingPanel)
    bpy.utils.unregister_class(GHOST_MASTER_HELPER_PT_GhostMasterAnimationPanel)
    bpy.utils.unregister_class(GHOST_MASTER_HELPER_PT_EntityEditingPanel)
    bpy.utils.unregister_class(GHOST_MASTER_HELPER_PT_WaypointMapPanel)

if __name__ == "__main__":
    register()
