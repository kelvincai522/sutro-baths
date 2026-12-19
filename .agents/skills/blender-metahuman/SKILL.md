---
name: blender-metahuman
description: Import, retarget, animate and quality-check a licensed MetaHuman in Blender. Use for dry turntables, BodyROM tests, corrective rigs, shoulder or clothing artifacts, SMPL-X or video motion transfer, and realistic character shots including swimmers.
---

# Blender MetaHuman

Start at the earliest **unverified** stage relevant to the request. Reuse good tests. For a review request, inspect supplied frames and motion before proposing changes. For production, render the requested output after the tests.

## Establish the baseline

- Record the actual Blender, importer, source character, skeleton, available LODs, texture sizes, motion provenance, frame rate and units. Check local tools and licensed inputs before choosing an import route. Keep character files, weights, footage and caches outside public source control.
- Keep an untouched import. Duplicate the rig for experiments. Record the neutral pose, bounding height, joint axes, root direction and transforms before changing the mapping.
- For a new character, render a dry turntable under neutral light. Include front, profile, rear and three-quarter views and close crops at delivery resolution. Check eyes, hairline, neck join, hands, feet and skin at grazing angles. Verify loaded image dimensions and render simplification settings before claiming a resolution upgrade.
- Test the unclothed rig in a solid diagnostic shader with appropriate coverage or use a fitted base layer. Use the supported BodyROM animation if available, otherwise label a local range-of-motion test accurately. Test arm elevation, cross-body reach, loaded push, spine bend, hip flexion and head turn. Compare correctives off/on on identical frames. Resolve deformation errors before adjusting timing.

## Transfer and direct the performance

Read [Performance and rig checks](references/performance.md) for source-specific mapping, fit validation, and shoulder, garment and contact diagnosis.

1. Align source and target time and rest frames. Save separate raw, mapped, stabilized and contact-adjusted takes. Keep the source side by side with the target from the source camera.
2. Check the worst pose and the frames around it from a second camera. Separate rig, cloth and motion failures by changing one layer per test. Add wetness, splash, groom dynamics and cinematic lighting after the mechanics work.
3. Check an entire cycle or transition at speed and in slow motion. Include entry and recovery. Track angular jumps and contact slip with [the motion checker](scripts/check_motion.py) when joint samples are available. Numeric checks alone cannot verify anatomical realism.
4. Render the requested duration, rate and framing. For a finished film use the delivery checks in the companion blender-location-film skill if installed. For independent review when requested, supply anonymized matched clips, ask for ranked defects with frames and body regions, and retest the corrected intervals. Report unresolved issues and distinguish reference video, fitted motion and Blender output.

Return the requested media, the rig and take identifiers, comparison frames and a short record of the checks actually performed. If a dependency is missing, name the affected stage and complete the available checks.
