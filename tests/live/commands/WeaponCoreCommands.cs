using System;
using System.Collections.Generic;
using System.Linq;
using Sandbox.Definitions;
using Sandbox.ModAPI;
using Sandbox.ModAPI.Interfaces;
using VRage.Game;
using VRage.Game.Components;
using VRage.Game.Entity;
using VRage.Game.ModAPI;
using VRage.ModAPI;

namespace SETestKit
{
	/// <summary>
	/// GVK_Weapons' own setk do commands (hub GVK-Settings#845). Compiled into the mod only while it is tested, against
	/// the mod whitelist, so WeaponCore's debug.log is checked outside the game by tests/check_wc_log.js.
	/// </summary>
	[MySessionComponentDescriptor(MyUpdateOrder.AfterSimulation)]
	public class WeaponCoreCommands : ModCommands
	{
		// Damage each grid took since its last "set <grid> dmg=0", summed after the game applied it (WeaponCore deals
		// damage through IMySlimBlock.DoDamage, so this sees every hit, primary and area).
		readonly Dictionary<long, double> damage = new Dictionary<long, double>();
		readonly Dictionary<long, int> hits = new Dictionary<long, int>();
		readonly Dictionary<string, long> tracked = new Dictionary<string, long>();
		readonly Dictionary<long, Dictionary<IMySlimBlock, double>> healthAtStart = new Dictionary<long, Dictionary<IMySlimBlock, double>>();
		bool hooked;

		void Track(IMyCubeGrid grid)
		{
			if (!hooked)
			{
				hooked = true;
				MyAPIGateway.Session.DamageSystem.RegisterAfterDamageHandler(0, (target, info) =>
				{
					var block = target as IMySlimBlock;
					if (block == null) return;
					var id = block.CubeGrid.EntityId;
					if (!damage.ContainsKey(id)) return;
					damage[id] += info.Amount;
					hits[id]++;
				});
			}
			damage[grid.EntityId] = 0;
			hits[grid.EntityId] = 0;
			tracked[grid.DisplayName] = grid.EntityId;
			var blocks = new List<IMySlimBlock>();
			grid.GetBlocks(blocks);
			healthAtStart[grid.EntityId] = blocks.ToDictionary(b => b, b => Health(b));
		}

		static double Health(IMySlimBlock block)
		{
			return Math.Max(0, block.Integrity - block.AccumulatedDamage);
		}

		// The blocks the grid had at "set <grid> dmg=0", also after they split off it.
		Dictionary<IMySlimBlock, double> Start(IMyCubeGrid grid)
		{
			Dictionary<IMySlimBlock, double> start;
			if (!healthAtStart.TryGetValue(grid.EntityId, out start)) throw new Exception("set " + grid.DisplayName + " dmg=0 first");
			return start;
		}

		// WeaponCore's mod API, just the focus (the lock a player sets with the middle mouse button). Fixed launchers
		// on GVK (BasicFixed_Tracking: PrimaryTracking off) fire only at a focus target. Handshake and delegate names:
		// Api/CoreSystemsApiBase.cs:551-694 in Ash-LikeSnow/WeaponCore 6e01748.
		const long WcChannel = 67549756549;
		Func<MyEntity, MyEntity, int, bool> setFocus;
		Func<MyEntity, int, MyEntity> getFocus;
		Func<MyEntity, long, bool> releaseFocus;
		Action<ICollection<MyDefinitionId>> coreWeapons;
		Func<MyEntity, int, VRage.MyTuple<MyDefinitionId, string, string, bool>> getMagazineMap;
		Func<MyEntity, int, bool, bool, bool> isReady;
		Func<MyEntity, int, VRage.MyTuple<bool, bool, bool, MyEntity>> getWeaponTarget;
		Func<MyEntity, bool> hasCoreWeapon;
		Action<MyEntity, bool, int> fireOnce;
		Func<MyEntity, object, int, double, bool> shootRequest;
		Action<MyEntity, int, List<VRage.MyTuple<VRageMath.Vector3D, VRageMath.Vector3D, VRageMath.Vector3D, VRageMath.Vector3D, VRageMath.MatrixD, VRageMath.MatrixD>>> getMuzzleInfo;

		void WcMessage(object message)
		{
			var api = message as IReadOnlyDictionary<string, Delegate>;
			if (api == null) return;
			Delegate d;
			if (api.TryGetValue("SetAiFocusBase", out d)) setFocus = d as Func<MyEntity, MyEntity, int, bool>;
			if (api.TryGetValue("GetAiFocusBase", out d)) getFocus = d as Func<MyEntity, int, MyEntity>;
			if (api.TryGetValue("ReleaseAiFocusBase", out d)) releaseFocus = d as Func<MyEntity, long, bool>;
			if (api.TryGetValue("GetCoreWeapons", out d)) coreWeapons = d as Action<ICollection<MyDefinitionId>>;
			if (api.TryGetValue("AddMonitorProjectile", out d)) addMonitor = d as Action<MyEntity, int, Action<long, int, ulong, long, VRageMath.Vector3D, bool>>;
			if (api.TryGetValue("RemoveMonitorProjectile", out d)) removeMonitor = d as Action<MyEntity, int, Action<long, int, ulong, long, VRageMath.Vector3D, bool>>;
			if (api.TryGetValue("GetProjectileState", out d)) projectileState = d as Func<ulong, VRage.MyTuple<VRageMath.Vector3D, VRageMath.Vector3D, float, float, long, string>>;
			if (api.TryGetValue("ToggleWeaponFireBase", out d)) toggleFire = d as Action<MyEntity, bool, bool, int>;
			if (api.TryGetValue("GetActiveAmmoBase", out d)) activeAmmo = d as Func<MyEntity, int, string>;
			if (api.TryGetValue("GetMagazineMap", out d)) getMagazineMap = d as Func<MyEntity, int, VRage.MyTuple<MyDefinitionId, string, string, bool>>;
			if (api.TryGetValue("IsWeaponReadyToFireBase", out d)) isReady = d as Func<MyEntity, int, bool, bool, bool>;
			if (api.TryGetValue("GetWeaponTargetBase", out d)) getWeaponTarget = d as Func<MyEntity, int, VRage.MyTuple<bool, bool, bool, MyEntity>>;
			if (api.TryGetValue("HasCoreWeaponBase", out d)) hasCoreWeapon = d as Func<MyEntity, bool>;
			if (api.TryGetValue("FireWeaponOnceBase", out d)) fireOnce = d as Action<MyEntity, bool, int>;
			if (api.TryGetValue("ShootRequest", out d)) shootRequest = d as Func<MyEntity, object, int, double, bool>;
			if (api.TryGetValue("GetMuzzleInfoBase", out d)) getMuzzleInfo = d as Action<MyEntity, int, List<VRage.MyTuple<VRageMath.Vector3D, VRageMath.Vector3D, VRageMath.Vector3D, VRageMath.Vector3D, VRageMath.MatrixD, VRageMath.MatrixD>>>;
		}

		// The fire trigger (runbook G10: the fixed small Flak Cannon has no AI to fire it). ToggleWeaponFire is ignored
		// while the shoot mode is "Auto (AI Controlled)" (Session/SessionUpdate.cs:576), so "fire=on" first sets Key
		// Toggle (ShootModes 2, EntityComp/Parts/Weapon/WeaponTypes.cs:304) through WeaponCore's "WC_Shoot Mode" combobox.
		Action<MyEntity, bool, bool, int> toggleFire;
		Func<MyEntity, int, string> activeAmmo;
		readonly Dictionary<long, bool> firing = new Dictionary<long, bool>();
		const string ShootMode = "WC_Shoot Mode";
		const long KeyToggle = 2;

		void Fire(IMyTerminalBlock weapon, string text)
		{
			if (toggleFire == null) throw new Exception("WeaponCore's API did not answer");
			bool on;
			if (!bool.TryParse(text == "on" ? "true" : text == "off" ? "false" : text, out on)) throw new Exception("fire=on or fire=off, not " + text);
			if (on && weapon.GetValue<long>(ShootMode) != KeyToggle)
			{
				weapon.SetValue<long>(ShootMode, KeyToggle);
				if (weapon.GetValue<long>(ShootMode) != KeyToggle)
					throw new Exception(weapon.CustomName + " kept shoot mode " + weapon.GetValue<long>(ShootMode) + ": WeaponCore refused Key Toggle");
			}
			toggleFire((MyEntity)weapon, on, true, 0);
			firing[weapon.EntityId] = on;
		}

		// A weapon's shells since "set <weapon> shots=0". WeaponCore's projectile monitor reports each projectile as it
		// spawns; only the weapon's active ammo counts, so flak fragments are left out. Ticks are game ticks, 60 a second.
		class ShotCount
		{
			public readonly List<int> Ticks = new List<int>();
			public string Ammo;
			public Action<long, int, ulong, long, VRageMath.Vector3D, bool> Monitor;

			// The longest pause between two shells (the reload), and how many shells came before it.
			public void Burst(out int shells, out int gap)
			{
				lock (Ticks)
				{
					shells = Ticks.Count;
					gap = 0;
					for (var i = 1; i < Ticks.Count; i++)
						if (Ticks[i] - Ticks[i - 1] > gap) { gap = Ticks[i] - Ticks[i - 1]; shells = i; }
				}
			}

			public double BurstSeconds()
			{
				int shells, gap;
				Burst(out shells, out gap);
				lock (Ticks) return shells == 0 ? 0 : (Ticks[shells - 1] - Ticks[0]) / 60.0;
			}

			// A pause is a gap of half a second or more (the Sentinel's 3.2 s burst pause or a reload); a near-instant
			// reload leaves a gap of a few ticks, which stays inside a run.
			public const int PauseTicks = 30;

			// Shells in each run between pauses, or each pause's length in ticks, in firing order.
			public string Runs(bool pauses)
			{
				var parts = new List<string>();
				lock (Ticks)
				{
					var run = Ticks.Count == 0 ? 0 : 1;
					for (var i = 1; i < Ticks.Count; i++)
					{
						var gap = Ticks[i] - Ticks[i - 1];
						if (gap < PauseTicks) { run++; continue; }
						parts.Add(pauses ? gap.ToString() : run.ToString());
						run = 1;
					}
					if (!pauses && run > 0) parts.Add(run.ToString());
				}
				return parts.Count == 0 ? "none" : string.Join(",", parts);
			}

			// Shells a second from the first shell to the last, pauses included.
			public double Rate()
			{
				lock (Ticks) return Ticks.Count < 2 ? 0 : (Ticks.Count - 1) * 60.0 / (Ticks[Ticks.Count - 1] - Ticks[0]);
			}
		}

		readonly Dictionary<long, ShotCount> shots = new Dictionary<long, ShotCount>();

		ShotCount Shots(IMyTerminalBlock weapon)
		{
			ShotCount count;
			if (!shots.TryGetValue(weapon.EntityId, out count)) throw new Exception("set " + weapon.CustomName + " shots=0 first");
			return count;
		}

		void CountShots(IMyTerminalBlock weapon)
		{
			if (addMonitor == null || projectileState == null || activeAmmo == null) throw new Exception("WeaponCore's API did not answer");
			ShotCount old;
			if (shots.TryGetValue(weapon.EntityId, out old) && removeMonitor != null) removeMonitor((MyEntity)weapon, 0, old.Monitor);
			var count = new ShotCount { Ammo = activeAmmo((MyEntity)weapon, 0) };
			count.Monitor = (w, part, id, target, pos, alive) =>
			{
				if (!alive || projectileState(id).Item6 != count.Ammo) return;
				lock (count.Ticks) count.Ticks.Add(MyAPIGateway.Session.GameplayFrameCounter);
			};
			shots[weapon.EntityId] = count;
			addMonitor((MyEntity)weapon, 0, count.Monitor);
		}

		// A launcher's missiles since "set <launcher> missiles=0" (runbook G10). WeaponCore calls the monitor when a
		// projectile spawns (alive) and when it is cleaned up; GetProjectileState still answers then, and Item4 is the
		// health left (BaseHealthPool): 0 means point defence shot it down, above 0 means it reached a target or expired.
		Action<MyEntity, int, Action<long, int, ulong, long, VRageMath.Vector3D, bool>> addMonitor, removeMonitor;
		Func<ulong, VRage.MyTuple<VRageMath.Vector3D, VRageMath.Vector3D, float, float, long, string>> projectileState;

		class MissileCount
		{
			public int Launched, ShotDown, Ended;
			public Action<long, int, ulong, long, VRageMath.Vector3D, bool> Monitor;
		}

		readonly Dictionary<long, MissileCount> missiles = new Dictionary<long, MissileCount>();

		MissileCount Missiles(IMyTerminalBlock launcher)
		{
			MissileCount count;
			if (!missiles.TryGetValue(launcher.EntityId, out count)) throw new Exception("set " + launcher.CustomName + " missiles=0 first");
			return count;
		}

		void CountMissiles(IMyTerminalBlock launcher)
		{
			if (addMonitor == null || projectileState == null) throw new Exception("WeaponCore's API did not answer");
			MissileCount old;
			if (missiles.TryGetValue(launcher.EntityId, out old) && removeMonitor != null) removeMonitor((MyEntity)launcher, 0, old.Monitor);
			var count = new MissileCount();
			count.Monitor = (weapon, part, id, target, pos, alive) =>
			{
				if (alive) { count.Launched++; return; }
				count.Ended++;
				if (projectileState(id).Item4 <= 0) count.ShotDown++;
			};
			missiles[launcher.EntityId] = count;
			addMonitor((MyEntity)launcher, 0, count.Monitor);
		}

		// Which missiles turn back after a miss (hub GVK-Settings#953). A missile that came within 200 m of the watched grid and
		// is then 100 m farther out than its nearest point has missed. Its turn is the largest angle between its heading at
		// that nearest point and any heading after it.
		class MissWatch
		{
			public IMyCubeGrid Grid;
			public readonly HashSet<ulong> Live = new HashSet<ulong>();
			// By missile: the nearest it came, its heading there, and once it has missed its turn in degrees.
			public readonly Dictionary<ulong, double> Nearest = new Dictionary<ulong, double>(), Missed = new Dictionary<ulong, double>();
			public readonly Dictionary<ulong, VRageMath.Vector3D> Heading = new Dictionary<ulong, VRageMath.Vector3D>();
			public Action<long, int, ulong, long, VRageMath.Vector3D, bool> Monitor;
		}

		readonly Dictionary<long, MissWatch> misses = new Dictionary<long, MissWatch>();

		MissWatch Misses(IMyTerminalBlock launcher)
		{
			MissWatch watch;
			if (!misses.TryGetValue(launcher.EntityId, out watch)) throw new Exception("set " + launcher.CustomName + " missed=<grid> first");
			return watch;
		}

		void WatchMisses(IMyTerminalBlock launcher, string grid)
		{
			if (addMonitor == null || projectileState == null) throw new Exception("WeaponCore's API did not answer");
			MissWatch old;
			if (misses.TryGetValue(launcher.EntityId, out old) && removeMonitor != null) removeMonitor((MyEntity)launcher, 0, old.Monitor);
			var watch = new MissWatch { Grid = GridNamed(grid) };
			watch.Monitor = (weapon, part, id, target, pos, alive) =>
			{
				lock (watch.Live)
				{
					if (alive) watch.Live.Add(id);
					else watch.Live.Remove(id);
				}
			};
			misses[launcher.EntityId] = watch;
			addMonitor((MyEntity)launcher, 0, watch.Monitor);
		}

		void UpdateMisses()
		{
			foreach (var watch in misses.Values)
			{
				if (watch.Grid.Closed) continue;
				lock (watch.Live)
					foreach (var id in watch.Live)
					{
						var state = projectileState(id);
						var distance = VRageMath.Vector3D.Distance(state.Item1, watch.Grid.WorldAABB.Center);
						var heading = VRageMath.Vector3D.Normalize(state.Item2);
						double turn, nearest;
						if (watch.Missed.TryGetValue(id, out turn))
						{
							var cos = Math.Max(-1, Math.Min(1, VRageMath.Vector3D.Dot(heading, watch.Heading[id])));
							watch.Missed[id] = Math.Max(turn, Math.Acos(cos) * 180 / Math.PI);
						}
						else if (!watch.Nearest.TryGetValue(id, out nearest) || distance < nearest)
						{
							watch.Nearest[id] = distance;
							watch.Heading[id] = heading;
						}
						else if (nearest < 200 && distance > nearest + 100) watch.Missed[id] = 0;
					}
			}
		}

		class HandTrace
		{
			public MyEntity Tool;
			public VRageMath.Vector3D Origin;
			public VRageMath.Vector3D Up;
			public IMyCubeGrid TargetGrid;
			public readonly List<ulong> Live = new List<ulong>();
			public readonly List<string> Lines = new List<string>();
			public int Launched, Ended;
			public Action<long, int, ulong, long, VRageMath.Vector3D, bool> Monitor;
		}

		HandTrace handTrace;
		int simTick;

		public override void UpdateAfterSimulation()
		{
			base.UpdateAfterSimulation();
			simTick++;
			if (projectileState != null) UpdateMisses();
			if (handTrace == null || projectileState == null) return;
			lock (handTrace.Live)
			{
				if (handTrace.Live.Count == 0 || simTick % 10 != 0) return;
				for (int i = 0; i < handTrace.Live.Count; i++)
				{
					var id = handTrace.Live[i];
					var st = projectileState(id);
					handTrace.Lines.Add(FormatSample("tick=" + simTick, id, st));
				}
			}
		}

		string FormatSample(string tag, ulong id, VRage.MyTuple<VRageMath.Vector3D, VRageMath.Vector3D, float, float, long, string> st)
		{
			var rel = st.Item1 - handTrace.Origin;
			var alt = VRageMath.Vector3D.Dot(rel, handTrace.Up);
			var distOrigin = rel.Length();
			var distTarg = handTrace.TargetGrid != null ? VRageMath.Vector3D.Distance(st.Item1, handTrace.TargetGrid.WorldAABB.Center) : -1;
			var spd = st.Item2.Length();
			return string.Format("{0} id={1} ammo={2} distO={3:0.0} alt={4:0.0} distT={5:0.0} spd={6:0.0} hp={7:0.00} tid={8}",
				tag, id, st.Item6 ?? "?", distOrigin, alt, distTarg, spd, st.Item4, st.Item5);
		}

		void StartHandTrace(IMyCharacter character, string targetName)
		{
			if (addMonitor == null || projectileState == null) throw new Exception("WeaponCore's API did not answer");
			var tool = character.EquippedTool as MyEntity;
			if (tool == null) throw new Exception("player has no equipped tool");
			if (handTrace != null && removeMonitor != null && handTrace.Tool != null)
				removeMonitor(handTrace.Tool, 0, handTrace.Monitor);
			var up = character.WorldMatrix.Up;
			if (character.Physics != null)
			{
				float g;
				var grav = MyAPIGateway.Physics.CalculateNaturalGravityAt(character.GetPosition(), out g);
				if (grav.LengthSquared() > 0.01) up = -VRageMath.Vector3D.Normalize(grav);
			}
			var t = new HandTrace
			{
				Tool = tool,
				Origin = character.GetPosition(),
				Up = up,
				TargetGrid = string.IsNullOrEmpty(targetName) || targetName == "0" || targetName == "none" ? null : GridNamed(targetName)
			};
			t.Monitor = (w, part, id, target, pos, alive) =>
			{
				var st = projectileState(id);
				lock (t.Live)
				{
					if (alive)
					{
						t.Launched++;
						t.Live.Add(id);
						t.Lines.Add(FormatSample("SPAWN@" + simTick + " tgtArg=" + target, id, st));
					}
					else
					{
						t.Ended++;
						t.Live.Remove(id);
						t.Lines.Add(FormatSample("END@" + simTick + " tgtArg=" + target, id, st));
					}
				}
			};
			handTrace = t;
			addMonitor(tool, 0, t.Monitor);
		}

		protected override void UnloadData()
		{
			MyAPIGateway.Utilities.UnregisterMessageHandler(WcChannel, WcMessage);
			base.UnloadData();
		}

		static IMyCubeGrid GridNamed(string name)
		{
			var found = new HashSet<IMyEntity>();
			MyAPIGateway.Entities.GetEntities(found, e => e is IMyCubeGrid && e.DisplayName == name);
			if (found.Count == 0) throw new Exception("no grid named " + name);
			return (IMyCubeGrid)found.First();
		}

		protected override void Register()
		{
			MyAPIGateway.Utilities.RegisterMessageHandler(WcChannel, WcMessage);
			MyAPIGateway.Utilities.SendModMessage(WcChannel, "ApiEndpointRequest");
			Adds<IMyTerminalBlock>("missiles", "missiles the launcher fired since set <launcher> missiles=0 (any value starts counting)",
				block => Missiles(block).Launched,
				(block, text) => CountMissiles(block));
			Adds<IMyTerminalBlock>("missiles.down", "of those, how many point defence shot down (ended with no health left)",
				block => Missiles(block).ShotDown);
			Adds<IMyTerminalBlock>("missiles.ended", "of those, how many have ended: shot down, hit or expired",
				block => Missiles(block).Ended);
			Adds<IMyTerminalBlock>("missed", "missiles that passed within 200 m of a grid and flew on 100 m, since set <launcher> missed=<grid>",
				block => Misses(block).Missed.Count,
				WatchMisses);
			Adds<IMyTerminalBlock>("missed.back", "of those, how many turned back: more than 120 degrees off their heading at the nearest point",
				block => Misses(block).Missed.Values.Count(turn => turn > 120));
			Adds<IMyTerminalBlock>("missed.turns", "each missile's largest turn after its miss, in degrees",
				block => string.Join(",", Misses(block).Missed.Values.Select(turn => Math.Round(turn))));
			Adds<IMyTerminalBlock>("fire", "the weapon's fire trigger through WeaponCore's API (fire=on sets shoot mode Key Toggle first)",
				block => { bool on; return firing.TryGetValue(block.EntityId, out on) && on ? "on" : "off"; },
				Fire);
			Adds<IMyTerminalBlock>("shots", "shells of the weapon's active ammo fired since set <weapon> shots=0 (any value starts counting)",
				block => { lock (Shots(block).Ticks) return Shots(block).Ticks.Count; },
				(block, text) => CountShots(block));
			Adds<IMyTerminalBlock>("shots.burst", "shells before the longest pause between two shells (the first burst)",
				block => { int shells, gap; Shots(block).Burst(out shells, out gap); return shells; });
			Adds<IMyTerminalBlock>("shots.burst.s", "seconds from the first shell to the last one of that burst",
				block => Math.Round(Shots(block).BurstSeconds(), 2));
			Adds<IMyTerminalBlock>("shots.gap", "seconds of the longest pause between two shells (the reload)",
				block => { int shells, gap; Shots(block).Burst(out shells, out gap); return Math.Round(gap / 60.0, 2); });
			Adds<IMyTerminalBlock>("shots.runs", "shells in each run between pauses of 0.5 s or more, in order (120,120,60)",
				block => Shots(block).Runs(false));
			Adds<IMyTerminalBlock>("shots.pauses", "each pause of 0.5 s or more, in ticks (60 a second), in order",
				block => Shots(block).Runs(true));
			Adds<IMyTerminalBlock>("shots.rate", "shells a second from the first shell to the last, pauses included",
				block => Math.Round(Shots(block).Rate(), 2));
			Adds<IMyCubeGrid>("focus", "the grid's WeaponCore focus target (set it to a grid name: the player's lock)",
				grid =>
				{
					if (getFocus == null) throw new Exception("WeaponCore's API did not answer");
					var target = getFocus((MyEntity)grid, 0);
					return target == null ? "none" : target.DisplayName;
				},
				(grid, text) =>
				{
					if (setFocus == null) throw new Exception("WeaponCore's API did not answer");
					if (!setFocus((MyEntity)grid, (MyEntity)GridNamed(text), 0))
						throw new Exception("WeaponCore refused " + text + " as " + grid.DisplayName + "'s focus");
				});
			// Runbook G1: the lock a handheld launcher takes when the player presses the middle mouse button. WeaponCore keeps a
			// handheld's focus on the holder's own AI, so the same API call reads it from the character.
			Adds<IMyCharacter>("lock", "the grid the player's handheld launcher has locked (the middle mouse button), or none",
				character =>
				{
					if (getFocus == null) throw new Exception("WeaponCore's API did not answer");
					var target = getFocus((MyEntity)character, 0);
					return target == null ? "none" : target.DisplayName;
				},
				(character, text) =>
				{
					if (setFocus == null || releaseFocus == null) throw new Exception("WeaponCore's API did not answer");
					if (text == "none")
					{
						releaseFocus((MyEntity)character, 0);
						return;
					}
					if (!setFocus((MyEntity)character, (MyEntity)GridNamed(text), 0))
						throw new Exception("WeaponCore refused " + text + " as character focus");
				});
			Adds<IMyCharacter>("hand.info", "WeaponCore status of the character's equipped handheld weapon",
				character =>
				{
					var tool = character.EquippedTool as MyEntity;
					if (tool == null) return "no tool";
					var wc = hasCoreWeapon != null && hasCoreWeapon(tool);
					var ammo = activeAmmo != null ? activeAmmo(tool, 0) : "?";
					var mag = getMagazineMap != null ? getMagazineMap(tool, 0) : new VRage.MyTuple<MyDefinitionId, string, string, bool>();
					var rdy = isReady != null && isReady(tool, 0, true, false);
					var tgt = getWeaponTarget != null ? getWeaponTarget(tool, 0) : new VRage.MyTuple<bool, bool, bool, MyEntity>();
					var muzzles = new List<VRage.MyTuple<VRageMath.Vector3D, VRageMath.Vector3D, VRageMath.Vector3D, VRageMath.Vector3D, VRageMath.MatrixD, VRageMath.MatrixD>>();
					if (getMuzzleInfo != null) getMuzzleInfo(tool, 0, muzzles);
					var mInfo = muzzles.Count > 0 ? string.Format("muzzleDir=({0:0.00},{1:0.00},{2:0.00})", muzzles[0].Item2.X, muzzles[0].Item2.Y, muzzles[0].Item2.Z) : "noMuzzle";
					var tName = tgt.Item4 != null ? tgt.Item4.DisplayName : (tgt.Item3 ? "fake" : (tgt.Item2 ? "proj" : "none"));
					return string.Format("tool={0} wc={1} ammo={2} mag={3}({4}) ready={5} hasTgt={6} tgt={7} {8}",
						tool.DefinitionId.HasValue ? tool.DefinitionId.Value.SubtypeName : "null", wc, ammo, mag.Item2, mag.Item1, rdy, tgt.Item1, tName, mInfo);
				});
			Adds<IMyCharacter>("hand.fire", "fires the equipped handheld weapon via WeaponCore API (once, on, off, req:none, req:<grid>)",
				character => "use set",
				(character, text) =>
				{
					var tool = character.EquippedTool as MyEntity;
					if (tool == null) throw new Exception("no equipped tool");
					if (text == "once") { fireOnce(tool, true, 0); return; }
					if (text == "on") { toggleFire(tool, true, true, 0); return; }
					if (text == "off") { toggleFire(tool, false, true, 0); return; }
					if (text.StartsWith("req:"))
					{
						var arg = text.Substring(4);
						object tObj = arg == "none" ? (object)(character.GetPosition() + character.WorldMatrix.Forward * 500) : (object)GridNamed(arg);
						if (!shootRequest(tool, tObj, 0, 0)) throw new Exception("ShootRequest returned false");
						return;
					}
					throw new Exception("hand.fire=once|on|off|req:none|req:<grid>");
				});
			Adds<IMyCharacter>("hand.trace", "flight trace of handheld missiles since set player hand.trace=<grid|0>",
				character =>
				{
					if (handTrace == null) return "none";
					lock (handTrace.Live)
						return string.Format("launched={0} ended={1} live={2}\n{3}", handTrace.Launched, handTrace.Ended, handTrace.Live.Count, string.Join("\n", handTrace.Lines));
				},
				StartHandTrace);
			Adds<IMyCharacter>("hand.ended", "how many handheld missiles ended since hand.trace started",
				character => handTrace == null ? 0 : handTrace.Ended);
			Adds<IMyCubeGrid>("dmg", "damage the grid took since set <grid> dmg=0 (any value starts counting)",
				grid => { double d; if (!damage.TryGetValue(grid.EntityId, out d)) throw new Exception("set " + grid.DisplayName + " dmg=0 first"); return Math.Round(d); },
				(grid, text) => Track(grid));
			Adds<IMyCubeGrid>("lost", "integrity the grid's blocks lost since set <grid> dmg=0; unlike dmg, a killing hit's overkill is left out",
				grid => Math.Round(Start(grid).Sum(b => b.Value - Health(b.Key))));
			Adds<IMyCubeGrid>("lost.inside", "of that, what blocks other than armor lost",
				grid => Math.Round(Start(grid).Where(b => b.Key.FatBlock != null).Sum(b => b.Value - Health(b.Key))));
			Adds<IMyCubeGrid>("lost.blocks", "how many of those blocks were destroyed", grid => Start(grid).Count(b => Health(b.Key) <= 0));
			On("took", "took <grid> [min] [max]", "prints the damage a grid took since set <grid> dmg=0, also after it was destroyed, and fails outside min..max", words =>
			{
				long id;
				if (words.Count == 0 || !tracked.TryGetValue(words[0], out id))
					throw new Exception("set " + (words.Count > 0 ? words[0] : "<grid>") + " dmg=0 first");
				var d = Math.Round(damage[id]);
				var text = words[0] + " took " + d + " damage in " + hits[id] + " hits";
				if (words.Count > 1 && d < double.Parse(words[1])) throw new Exception(text + ", below " + words[1]);
				if (words.Count > 2 && d > double.Parse(words[2])) throw new Exception(text + ", above " + words[2]);
				return text;
			});
			Adds<IMyCubeGrid>("dmg.hits", "how many times the grid took damage since set <grid> dmg=0",
				grid => { int n; if (!hits.TryGetValue(grid.EntityId, out n)) throw new Exception("set " + grid.DisplayName + " dmg=0 first"); return n; });

			On("wc-load", "wc-load", "fails when a GVK_Weapons weapon block is not a WeaponCore weapon: its CoreParts definition did not load", words =>
			{
				if (coreWeapons == null) throw new Exception("WeaponCore's API did not answer: WeaponCore did not load");
				var loaded = new HashSet<MyDefinitionId>();
				coreWeapons(loaded);
				var missing = new List<string>();
				var mine = 0;
				foreach (var def in MyDefinitionManager.Static.GetAllDefinitions())
				{
					if (!(def is MyWeaponBlockDefinition || def is MyConveyorSorterDefinition)) continue;
					if (def.Context == null || def.Context.IsBaseGame || !def.Context.ModName.Contains("GVK_Weapons")) continue;
					mine++;
					if (!loaded.Contains(def.Id)) missing.Add(def.Id.ToString());
				}
				if (missing.Count > 0)
					throw new Exception(missing.Count + " of " + mine + " GVK_Weapons weapon blocks are not WeaponCore weapons:\n" + string.Join("\n", missing));
				return mine + " GVK_Weapons weapon blocks, all WeaponCore weapons (" + loaded.Count + " WeaponCore weapons loaded)";
			});
		}
	}
}
