using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using Sandbox.ModAPI;
using VRage.FileSystem;
using VRage.Game.Components;
using VRage.Game.Entity;
using VRage.Game.ModAPI;
using VRage.ModAPI;

namespace SETestKit
{
	/// <summary>
	/// GVK_Weapons' own setk do commands (hub GVK-Settings#845). Compiled into the mod only while it is tested; setk
	/// runs it outside the game's sandbox, so it may read WeaponCore's files.
	/// </summary>
	[MySessionComponentDescriptor(MyUpdateOrder.NoUpdate)]
	public class WeaponCoreCommands : ModCommands
	{
		// WeaponCore lines that are normal for GVK_Weapons, written on every load (Ash-LikeSnow/WeaponCore 6e01748):
		// - "has the vanilla subtype" / "was overriden": a GVK definition replaces a vanilla weapon
		//   (SessionModHandlers.cs:156, SessionInit.cs:359).
		// - Proximity Flak's 10 m collision size: its burst is meant to be that wide (runbook G10).
		static readonly Regex Normal = new Regex(
			@" - (Logging Started|WC Version: \d+" +
			@"|WeaponDef '[^']+' has the vanilla subtype \S+ with: a different part name" +
			@"|WeaponDef '[^']+' was overriden for \S+! prev prio: -2147483648 --> new prio: 0, old mod: \S+, new mod: GVK_Weapons" +
			@"|Proximity Flak has large largeCollisionSize: 10 meters)");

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

		void WcMessage(object message)
		{
			var api = message as IReadOnlyDictionary<string, Delegate>;
			if (api == null) return;
			Delegate d;
			if (api.TryGetValue("SetAiFocusBase", out d)) setFocus = d as Func<MyEntity, MyEntity, int, bool>;
			if (api.TryGetValue("GetAiFocusBase", out d)) getFocus = d as Func<MyEntity, int, MyEntity>;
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

			On("wc-load", "wc-load", "fails on any line in WeaponCore's debug.log that is not a normal GVK_Weapons load line", words =>
			{
				var storage = Path.Combine(MyFileSystem.UserDataPath, "Storage");
				var folder = Directory.GetDirectories(storage, "*_CoreSystems").FirstOrDefault();
				if (folder == null)
					throw new Exception("no WeaponCore storage folder in " + storage + ": WeaponCore did not load");
				string[] lines;
				using (var stream = new FileStream(Path.Combine(folder, "debug.log"), FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
				using (var reader = new StreamReader(stream))
					lines = reader.ReadToEnd().Split('\n').Select(l => l.TrimEnd('\r')).Where(l => l.Length > 0).ToArray();
				if (!lines.Any(l => l.Contains("WC Version:")))
					throw new Exception("WeaponCore's debug.log has no WC Version line: WeaponCore did not finish loading");
				var bad = lines.Where(l => !Normal.IsMatch(l)).ToList();
				if (bad.Count > 0)
					throw new Exception(bad.Count + " unexpected WeaponCore log lines:\n" + string.Join("\n", bad.Take(20)));
				var replaced = lines.Count(l => l.Contains("was overriden"));
				return lines.Length + " lines, " + replaced + " vanilla weapons replaced by GVK_Weapons, no errors";
			});
		}
	}
}
