from backend.app.providers.consensus_result import ConsensusResult


class ResponseVerifier:
    """
    Performs final validation of the consensus result.
    """

    def verify(
        self,
        consensus: ConsensusResult,
    ) -> ConsensusResult:

        if not consensus.answer.strip():

            consensus.answer = (
                "No valid response was produced."
            )

        if consensus.successful_providers == 0:

            consensus.disagreements.append(
                "All providers failed."
            )

        if len(consensus.answer) < 20:

            consensus.disagreements.append(
                "Answer is unusually short."
            )

        return consensus


response_verifier = ResponseVerifier()