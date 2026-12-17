import { useState } from "react";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { CheckCircle, RotateCw } from "lucide-react";

export default function ApprovalCenterPage() {
  const [simId, setSimId] = useState("1");
  const [loading, setLoading] = useState(false);

  const approve = async () => {
    setLoading(true);
    try {
      await api.approveSimulation(simId);
      await api.commitSimulation(simId);
      alert("Simulation approved and committed");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Approval failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Approval Center</h1>
        <p className="text-slate-600">Review and approve simulation alternatives for commit to the active schedule.</p>
      </div>

      <Card className="bg-white border max-w-lg">
        <CardHeader>
          <CardTitle>Approve &amp; Commit</CardTitle>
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
              onClick={approve}
              disabled={loading}
              className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-60 flex items-center justify-center gap-2"
            >
              {loading ? <RotateCw className="h-4 w-4 animate-spin" /> : <CheckCircle className="h-4 w-4" />}
              Approve and Commit
            </button>
            <p className="text-xs text-slate-500">Version validation ensures the base schedule matches before commit.</p>
          </div>
        </CardContent>
      </Card>

      <Card className="bg-white border">
        <CardHeader>
          <CardTitle>Approval Workflow</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Step</TableHead>
                <TableHead>Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {[1, 2, 3, 4, 5, 6].map((i) => (
                <TableRow key={i}>
                  <TableCell className="text-sm">{["Select simulation", "Validate version", "Review alternatives", "Administrator approval", "Transactional commit", "Publish schedule"][i - 1]}</TableCell>
                  <TableCell className="text-sm text-green-600">
                    <CheckCircle className="h-4 w-4 inline" /> Ready
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}