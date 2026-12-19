# Performance and rig checks

## Choose one motion source

- **Authored clip or motion generator** — Inspect the actual output of tools such as Kimodo or MotionBricks. Identify skeleton, axis convention, rest pose, local vs global rotations and frame times. Use direct skeletal transfer for compatible clips. Keep candidates separate for comparisons. Only blend for a specified transition or a demonstrated gap.
- **Video** — Retain original timestamps. Split at cuts. Track camera motion separately from root motion. For a four-view fit from one clip, keep the original and synthesize three complementary angles. For example, generate SPACE orbits at representative poses and propagate the chosen angles temporally with GRID when available. Keep the original frame index across every view. Check identity, limb side, depth ordering, contact geometry and camera consistency on each transition. Mask occlusions and discard inconsistent views. Synthetic views are estimates, never independent ground truth.
- **Body fit** — When available, run MAMMA-FF with the supported camera and view inputs. Save raw body parameters, shape, joint order, hand convention, camera solution, visibility and confidence. Verify joint count and parameter layout from the export itself. Reproject into the original clip, comparing wrists, elbows, shoulders, hips and visible feet against independent tracks. Inspect hidden limbs from the side. Mark invented motion explicitly. Keep a clean fit before adding artistic constraints.

## Transfer to the rig

1. Align a neutral body with the destination using a single scale from stable landmarks. Convert cm to m once when appropriate. Check left/right, handedness and up/forward axes with an asymmetric pose. Calibrate a known reach and a measured root displacement.
2. For SMPL or SMPL-X use an available compatible adapter such as SOMA-X. Compare neutral and shape-aware fits on the same reach. Check hand mean and finger order. Preserve the animated pelvis relative to the traveling root. Avoid applying root translation twice.
3. Transfer rest-relative rotation in the target joint basis. For local rotations expressed as rest times delta, compute delta = inverse(source_rest) × source_pose. If B maps source joint coordinates to target joint coordinates, use target_rest × B × delta × inverse(B). Verify actual matrix conventions on one bone. Remove shear before extracting rotations. Normalize and sign-align quaternions before interpolation.
4. Separate twist from swing. Respect the target's clavicle, upper-arm twist and helper drivers. Avoid baking a helper and then driving it again. Check evaluated vertices on the exported rig. A surviving bone name does not demonstrate that its corrective driver survived.
5. Stabilize low-confidence jumps before solving contacts. Preserve anticipation, changes of speed, small asymmetries and breathing. Compare shoulder and pelvis trajectories at real time. Avoid smoothing across impacts and cuts.

## Diagnose a loaded rise or climb

| Observation | Isolation test | Next change |
| --- | --- | --- |
| Collar caves in during push | Compare bare rig with fitted clothing, front and rear, before and after peak load | If both fail, inspect scapular travel, clavicle rotation, neck seam weights and pose correctives. If cloth alone fails, rebuild the neckline in neutral pose and retest its weights, thickness and clearance. |
| Wrist stays fixed but hand floats | Mark palm, thumb and fingertips in prop space | Solve palm point and normal, then thumb and finger curl. Ease grip and release over observed frames. |
| Body rises like a lift | Plot wrist support, elbow extension, sternum and pelvis height against the source | Restore weight transfer, torso lean and delayed lower-body recovery before adding secondary motion. |
| Wet skin looks plastic | Compare dry and wet crops with identical exposure | Check base color, non-color normal and roughness inputs, tangent basis, roughness variation, localized water film and hair clumps. |

## Sample a motion check

Write CSV with header `frame,joint,x,y,z,qw,qx,qy,qz`. Use consecutive integer frames, positions in meters and nonzero quaternions. For a moving grip use a prop-relative transform. In Blender sample after setting the frame, using the evaluated armature and prop. For example, given scene, arm, prop, bone name, local palm offset as a mathutils Vector and csv.writer named writer, run this inside the frame loop.

```python
scene.frame_set(frame)
deps = bpy.context.evaluated_depsgraph_get()
rig = arm.evaluated_get(deps)
hand = rig.matrix_world @ rig.pose.bones[bone].matrix
relative = prop.evaluated_get(deps).matrix_world.inverted() @ hand
point = (relative @ offset) * scene.unit_settings.scale_length
writer.writerow([frame, bone, *point, *relative.to_quaternion()])
```

Use unit-scale prop transforms. For free joints use world space. From the skill directory run, for example,

```sh
python3 scripts/check_motion.py take.csv --max-degrees 30 --contact hand_l 42 67 0.012
```

This flags steps over 30 degrees per sample and drift over 12 mm from the first contact sample, inclusive. Repeat --contact for other holds. Select tolerances from source cadence and prop clearance. A stationary but misplaced palm can pass. Inspect the actual contact surface.
