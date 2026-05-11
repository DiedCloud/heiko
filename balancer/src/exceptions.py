class BalancerError(Exception):
    pass


class WorkerNotFoundError(BalancerError):
    pass


class TaskNotFoundError(BalancerError):
    pass


class NoActiveWorkersError(BalancerError):
    pass


class TaskAlreadyCompletedError(BalancerError):
    pass
