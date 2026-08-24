from backend.app.core.kernel import kernel


def test_kernel_start():

    kernel.start()

    info = kernel.info()

    assert info["kernel"] == "QIP Kernel"
    assert info["status"] == "online"
    assert "version" in info