# Julia smoke suite (stdlib-only): the Julia side of the b-correction
# constants and the Rodrigues rotation, kept dependency-free so CI can run
# it with a bare julia executable. The Python mirror of the same invariants
# lives in nsb_kit (rotation.py, constants.py); this script is the
# cross-language agreement gate.

using LinearAlgebra

const B_EXACT = 1.0 / (4.0 * pi + 2.0 * sqrt(3.0))
const THETA = asin(B_EXACT)

function rodrigues(theta::Float64, axis::Vector{Float64})
    n = sqrt(sum(axis .^ 2))
    a = axis ./ n
    K = [0.0 -a[3] a[2]; a[3] 0.0 -a[1]; -a[2] a[1] 0.0]
    I = [1.0 0.0 0.0; 0.0 1.0 0.0; 0.0 0.0 1.0]
    I * cos(theta) .+ (1.0 - cos(theta)) .* (a * a') .+ sin(theta) .* K
end

function main()
    failures = String[]

    # 1. the constant b agrees with the Python float value
    if abs(B_EXACT - 0.06238119412102824) > 1e-16
        push!(failures, "b deviates from the Python float64 reference")
    end
    if !(0.062 < B_EXACT < 0.063)
        push!(failures, "b outside the Lean bounds (0.062, 0.063)")
    end

    # 2. the rotation angle in degrees matches the published digits
    theta_deg = rad2deg(THETA)
    if abs(theta_deg - 3.5765013142837216) > 1e-14
        push!(failures, "theta_b (deg) deviates from the published value")
    end

    # 3. Rodrigues: orthogonality, det=+1, trace identity, axis fixed
    axis = [0.3, -0.5, sqrt(1.0 - 0.09 - 0.25)]
    R = rodrigues(THETA, axis)
    if norm(R' * R - I) > 1e-14
        push!(failures, "R is not orthogonal to machine zero")
    end
    if abs(det(R) - 1.0) > 1e-14
        push!(failures, "det(R) != +1")
    end
    if abs(tr(R) - (1.0 + 2.0 * cos(THETA))) > 1e-14
        push!(failures, "trace identity broken")
    end
    if norm(R * axis ./ norm(axis) - axis ./ norm(axis)) > 1e-13
        push!(failures, "the rotation axis is not fixed")
    end

    # 4. energy neutrality on a random vector: |Ru| == |u|
    u = [0.7, -1.3, 2.4]
    if abs(norm(R * u) - norm(u)) > 1e-15
        push!(failures, "rotation changed the norm of a vector")
    end

    # 5. KdV soliton travelling-wave identity (pure arithmetic, stdlib only)
    c = 1.5
    k = sqrt(c) / 2.0
    for xi in (-2.0, -0.7, 0.0, 0.9, 3.1)
        e = exp(-abs(xi) * k)
        s = (2.0 * e / (1.0 + e * e))^2
        t = tanh(xi * k)
        u1 = (c / 2.0) * s
        up = -(c * sqrt(c) / 2.0) * s * t
        uppp = (c * c * sqrt(c) / 2.0) * s * t * (2.0 * s - t * t)
        residual = -c * up + 6.0 * u1 * up + uppp
        if abs(residual) > 1e-12
            push!(failures, "KdV soliton residual $residual at xi=$xi")
        end
    end

    if isempty(failures)
        println("JULIA SMOKE: OK (constants, Rodrigues, energy neutrality, KdV soliton)")
        return 0
    else
        println("JULIA SMOKE: FAIL")
        foreach(f -> println("  - ", f), failures)
        return 1
    end
end

main()
