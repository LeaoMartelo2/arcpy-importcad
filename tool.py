import arcpy
import os

cad_file = arcpy.GetParameterAsText(0)
cad_layers_input = arcpy.GetParameterAsText(1)
spatial_ref_input = arcpy.GetParameter(2)

try:
    tool_params = arcpy.GetParameterInfo()
    arcpy.AddMessage(f"[DEBUG] detected {len(tool_params)} configured parameters")
    for idx, p in enumerate(tool_params):  
        arcpy.AddMessage(f"    -> index [{idx}]: name:'{p.name}', direction: '{p.direction}', type: '{p.type}'")
except Exception as e:
    arcpy.AddMessage(f"[DEBUG] Could not read tool parameters: {e}")

output_indices = {
        "Point": 3,
        "Polyline": 4,
        "Polygon": 5,
        "Multipatch": 6,
        "Annotation": 7
}

geom_mapping = {
        "Point": "POINT",
        "Polyline": "POLYLINE",
        "Polygon": "POLYGON",
        "Multipatch": "MULTIPATCH",
        "Annotation": "ANNOTATION"
}

try:
    if not os.path.exists(cad_file):
        raise FileNotFoundError(f"CAD file not found at: {cad_file}")

    file_size_mb = os.path.getsize(cad_file) / (1024 * 1024)
    arcpy.AddMessage(f"[DEBUG] CAD file size: {file_size_mb:.2f} MB")

    if file_size_mb > 10.0:
        raise ValueError(f"File is too large ({file_size_mb:.2f}MB). Limit is 10MB.")

    target_sr = spatial_ref_input if spatial_ref_input else arcpy.SpatialReference(31982)
    arcpy.env.outputCoordinateSystem = target_sr
    arcpy.env.overwriteOutput = True
    output_gdb = arcpy.env.scratchGDB

    selected_layers = [layer.strip().replace("'", "") for layer in cad_layers_input.split(";")]
    populated_layers_paths = []

    for cad_type, param_idx in output_indices.items():
        feature_class_name = f"CAD_{cad_type}_FC"
        output_fc = os.path.join(output_gdb, feature_class_name)
        input_cad_features = os.path.join(cad_file, cad_type)

        if cad_type in selected_layers and arcpy.Exists(input_cad_features):
            arcpy.AddMessage(f"[DEBUG] Converting {cad_type}...")
            arcpy.management.CopyFeatures(input_cad_features, output_fc)
            populated_layers_paths.append((output_fc, f"CAD_{cad_type}"))
        else:
            arcpy.management.CreateFeatureClass(output_gdb, feature_class_name, geom_mapping[cad_type], spatial_reference=target_sr)

        if param_idx < len(tool_params):
            if tool_params[param_idx].direction == "Output":
                arcpy.SetParameter(param_idx, output_fc)

    try:
        aprx = arcpy.mp.ArcGISProject("CURRENT")
        active_map = aprx.activeMap 
        if active_map and populated_layers_paths:
            group_name = "Imported CAD features"
            group_layer = next((lyr for lyr in active_map.listLayers() if lyr.isGroupLayer and lyr.name == group_name), None)
            if not group_layer:
                group_layer = active_map.createGroupLayer(group_name)

            for fc_path, layer_name in populated_layers_paths:
                temp_layer = arcpy.management.MakeFeatureLayer(fc_path, layer_name)
                active_map.addLayerToGroup(group_layer, temp_layer.getOutput(0))
    except Exception as e:
        arcpy.AddWarning(f"[WARNING] Could not add layers to map: {e}")

    arcpy.AddMessage("[DEBUG] Success, processing complete.")

except arcpy.ExecuteError:
    arcpy.AddError(arcpy.GetMessages(2))  
except Exception as e:
    arcpy.AddError(f"[ERROR] {str(e)}")
