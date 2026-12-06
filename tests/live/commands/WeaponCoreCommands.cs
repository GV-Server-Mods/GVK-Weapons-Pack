using System;
using System.Collections.Generic;
using System.Linq;
using Sandbox.Definitions;
using Sandbox.ModAPI;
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
	[MySessionComponentDescriptor(MyUpdateOrder.NoUpdate)]
	public class WeaponCoreCommands : ModCommands
	{
		// Damage each grid took since its last "set <grid> dmg=0", summed after the game applied it (WeaponCore deals
		// damage through IMySlimBlock.DoDamage, so this sees every hit, primary and area).
		readonly Dictionary<long, double> damage = new Dictionary<long, double>();
		readonly Dictionary<long, int> hits = new Dictionary<long, int>();
		readonly Dictionary<string, long> tracked = new Dictionary<string, long>();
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
		}

		// WeaponCore's mod API, just the focus (the lock a player sets with the middle mouse button). Fixed launchers
		// on GVK (BasicFixed_Tracking: PrimaryTracking off) fire only at a focus target. Handshake and delegate names:
		// Api/CoreSystemsApiBase.cs:551-694 in Ash-LikeSnow/WeaponCore 6e01748.
		const long WcChannel = 67549756549;
		Func<MyEntity, MyEntity, int, bool> setFocus;
		Func<MyEntity, int, MyEntity> getFocus;
		Action<ICollection<MyDefinitionId>> coreWeapons;

		void WcMessage(object message)
		{
			var api = message as IReadOnlyDictionary<string, Delegate>;
			if (api == null) return;
			Delegate d;
			if (api.TryGetValue("SetAiFocusBase", out d)) setFocus = d as Func<MyEntity, MyEntity, int, bool>;
			if (api.TryGetValue("GetAiFocusBase", out d)) getFocus = d as Func<MyEntity, int, MyEntity>;
			if (api.TryGetValue("GetCoreWeapons", out d)) coreWeapons = d as Action<ICollection<MyDefinitionId>>;
			if (api.TryGetValue("AddMonitorProjectile", out d)) addMonitor = d as Action<MyEntity, int, Action<long, int, ulong, long, VRageMath.Vector3D, bool>>;
			if (api.TryGetValue("RemoveMonitorProjectile", out d)) removeMonitor = d as Action<MyEntity, int, Action<long, int, ulong, long, VRageMath.Vector3D, bool>>;
			if (api.TryGetValue("GetProjectileState", out d)) projectileState = d as Func<ulong, VRage.MyTuple<VRageMath.Vector3D, VRageMath.Vector3D, float, float, long, string>>;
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
			Adds<IMyCubeGrid>("dmg", "damage the grid took since set <grid> dmg=0 (any value starts counting)",
				grid => { double d; if (!damage.TryGetValue(grid.EntityId, out d)) throw new Exception("set " + grid.DisplayName + " dmg=0 first"); return Math.Round(d); },
				(grid, text) => Track(grid));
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
