// Render choreography for coffee_weighing_system.step — loaded by CAD Viewer & snapshot --animation.
export const clips = {
  cycle: {
    label: "Feeding & Indexing Cycle",
    duration: 6.0,
    loop: true,
    update(t, m) {
      // Phase 1 (0..1.5s): entry cup moves from Y=130 to pocket at Y=65
      const u1 = Math.min(Math.max(t / 1.5, 0), 1);
      // Phase 2 (1.5..3.0s): starwheel indexes 90 deg CCW
      const u2 = Math.min(Math.max((t - 1.5) / 1.5, 0), 1);
      // Phase 3 (3.0..4.5s): auger + coupler spin 720 deg to dose coffee
      const u3 = Math.min(Math.max((t - 3.0) / 1.5, 0), 1);
      // Phase 4 (4.5..6.0s): filled cup exits down -Y ramp into collection tray
      const u4 = Math.min(Math.max((t - 4.5) / 1.5, 0), 1);

      const idxDeg = 90 * u2;
      m.get("rotary_starwheel").rotate([0, 0, 1], idxDeg, [0, 0, 49.5]);

      const augerDeg = 720 * u3;
      m.get("yellow_auger").rotate([1, 0, 0], augerDeg, [-163, 0, 128]);
      m.get("auger_coupler").rotate([1, 0, 0], augerDeg, [-186.5, 0, 128]);

      // Entry cup slides into +Y pocket then orbits 90 deg CCW to (-65, 0)
      m.get("coffee_cup_entry")
        .translate([0, -65 * u1, 0])
        .rotate([0, 0, 1], idxDeg, [0, 0, 54]);

      // Filling cup orbits 90 deg CCW to (0, -65), then slides down exit ramp (-Y, -Z)
      const rampDrop = u4 < 0.25 ? 0 : Math.min((u4 - 0.25) / 0.45, 1) * -42;
      m.get("coffee_cup_filling")
        .rotate([0, 0, 1], idxDeg, [0, 0, 54])
        .translate([0, -105 * u4, rampDrop]);
    },
  },
};
