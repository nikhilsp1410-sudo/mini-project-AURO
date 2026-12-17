import { useState } from "react";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { ShieldAlert, BarChart3 } from "lucide-react";

export default function AlternativeComparisonPage() {
  const [simId, setSimId] = useState("1");
  const [alternatives, setAlternatives] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const loadAlternatives = async () => {
    setLoading(true);
    try {
      const res = await api.getSimulation(simId);
      setAlternatives(res.alternatives || []);
    } catch {
      setAlternatives([]);
    } finally {
      setLoading(false);
    }
  };

  const approve = async (id: string) => {
    try {
      await api.approveSimulation(id);
      alert("Approved");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Approval failed");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Alternative Comparison</h1>
        <p className="text-slate-600">Compare simulation alternatives side-by-side with disruption metrics.</p>
      </div>

      <Card className="bg-white border max-w-lg">
        <CardHeader>
          <CardTitle>Select Simulation</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <label className="text-sm font-medium text-slate-700">Simulation ID</label>
            <input
              className="border rounded px-3 py-2 w-full"
              value={simId}
              onChange={(e) => setSimId(e.target.value)}
            />
            <button
              onClick={loadAlternatives}
              disabled={loading}
              className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-60 flex items-center justify-center gap-2"
            >
              {loading ? <BarChart3 className="h-4 w-4 animate-spin" /> : <ShieldAlert className="h-4 w-4" />}
              Load Alternatives
            </button>
          </div>
        </CardContent>
      </Card>

      <Card className="bg-white border">
        <CardHeader>
          <CardTitle>Alternatives</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Alternative</TableHead>
                  <TableHead>Changed Assignments</TableHead>
                  <TableHead>Unresolved Conflicts</TableHead>
                  <TableHead>Objective Score</TableHead>
                  <TableHead>Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {alternatives.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={5} className="text-center text-slate-400 py-4">No alternatives</TableCell>
                  </TableRow>
                ) : (
                  alternatives.map((a, i) => (
                    <TableRow key={i}>
                      <TableCell className="font-mono text-xs">Alt {i + 1}</TableCell>
                      <TableCell className="text-sm">{a.changed_assignments || 0}</TableCell>
                      <TableCell className="text-sm">{a.unresolved_conflicts || 0}</TableCell>
                      <TableCell className="text-sm">{a.objective_score?.toFixed(2) || "—"}</TableCell>
                      <TableCell>
                        <button
                          onClick={() => approve(a.id || simId)}
                          className="text-blue-600 text-sm hover:underline"
                        >
                          Approve
                        </button>
                      </TableCell>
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