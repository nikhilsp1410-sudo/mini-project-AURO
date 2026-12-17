import { useState } from "react";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Play, RefreshCw } from "lucide-react";

export default function SimulationCenterPage() {
  const [baseVersion, setBaseVersion] = useState("1");
  const [simulations, setSimulations] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const createSimulation = async () => {
    setLoading(true);
    try {
      const res = await api.createSimulation({
        base_schedule_version_id: baseVersion,
        trigger_unavailability_id: undefined,
        status: "running",
      });
      setSimulations((prev) => [res, ...prev]);
    } catch (err: any) {
      alert(err.response?.data?.detail || "Simulation failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Simulation Center</h1>
        <p className="text-slate-600">Run what-if simulations for resource unavailability without affecting the active timetable.</p>
      </div>

      <Card className="bg-white border max-w-lg">
        <CardHeader>
          <CardTitle>Create Simulation</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <label className="text-sm font-medium text-slate-700">Base Schedule Version</label>
            <input
              className="border rounded px-3 py-2 w-full"
              value={baseVersion}
              onChange={(e) => setBaseVersion(e.target.value)}
            />
            <button
              onClick={createSimulation}
              disabled={loading}
              className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-60 flex items-center justify-center gap-2"
            >
              {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              Run Simulation
            </button>
            <p className="text-xs text-slate-500">Active timetable remains unchanged during simulation.</p>
          </div>
        </CardContent>
      </Card>

      <Card className="bg-white border">
        <CardHeader>
          <CardTitle>Simulation History</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>ID</TableHead>
                  <TableHead>Base Version</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Objective Score</TableHead>
                  <TableHead>Created</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {simulations.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={5} className="text-center text-slate-400 py-4">No simulations</TableCell>
                  </TableRow>
                ) : (
                  simulations.map((s, i) => (
                    <TableRow key={i}>
                      <TableCell className="font-mono text-xs">{s.simulation_id || `sim_${i + 1}`}</TableCell>
                      <TableCell className="text-sm">{s.base_schedule_version_id}</TableCell>
                      <TableCell className="text-sm">{s.status}</TableCell>
                      <TableCell className="text-sm">{s.objective_score?.toFixed(2) || "—"}</TableCell>
                      <TableCell className="text-sm text-slate-500">{new Date().toLocaleDateString()}</TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}