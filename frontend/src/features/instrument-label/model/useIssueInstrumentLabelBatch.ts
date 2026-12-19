import { useMutation } from "@tanstack/react-query";

import { issueInstrumentLabelBatch } from "../api/issueInstrumentLabelBatch";

export function useIssueInstrumentLabelBatch() {
  return useMutation({
    mutationFn: issueInstrumentLabelBatch,
  });
}
