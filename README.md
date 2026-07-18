# importcad arcGIS pro custom tool 

This attempts to work both locally in arcGIS pro and as a WebAppBuilder widget, to overlay the selected cad features on top of the current map

### If you're an engineer and work with arcgis you can figure how to add this as a custom tool on your own

This tool returns 5 feature classes always, as WebAppBuilder does not alllow you to return a variable ammount of Layers, so the unselected features will be returned as empty layers, and will not be grouped inside the "Imported CAD features" group, for easier deletion. This does not affect webappbuilder, as it just ignores empty layers, but does not allow variable quantity of retuned classes.

## Parameters:

| argument id | name | type | direction | I/O type | Multivalue? | etc |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | cad_file | File | Input | Required | No | Do not use CAD File type, just regular File |
| 1 | cad_features | String | Input | Required | Yes | select Valuelist and add: Polygon, Polyline, Point, Multipatch and Annotation |
| 2 | spatial_Ref  | Spatial Reference | Input | Optional | No | Defaults to Sirgas 2000 UTM 22S |
| 3 | out_points | Feature Class | Output | Derived | No | |
| 4 | out_polygon | Feature Class | Output | Derived | No | |
| 5 | out_polyline | Feature Class | Output | Derived | No | |
| 6 | out_multipatch | Feature Class | Output | Derived | No | |
| 7 | out_annotation | Feature Class | Output | Derived | No | |
